"""De dagelijkse run (besluit 33, 49, 50, 54).

Soorten runs:
- hoofd:      prijzen en weer ophalen (ook de historische weersverwachtingen), datasets en features bijwerken,
              gemiste dagen inhalen, model hertrainen als het ouder is dan `hertrain_elke_dagen`, voorspellen,
              kalibreren, archiveren en de JSON voor de site schrijven.
- verversing: alleen de actuele weersverwachting (en prijzen) ophalen en opnieuw voorspellen met het bestaande model.
- inhaal:     een gemiste hoofdrun, achteraf uitgerekend met de weersverwachting zoals die toen was (previous runs),
              precies zoals de backtest. Zo blijft de historie voor kalibratie en scores zonder gaten.
- auto:       hoofd als er voor het huidige voorspelmoment nog geen hoofdrun is, anders verversing.
- middag:     hoofd in de eerste poging waarin de prijzen voor morgen binnen zijn, anders niets doen (rooster online).

Het voorspelmoment (origin) is de dag waarop de laatst bekende day-ahead dag bekend werd: laatst bekende dag min 1.
Zijn de prijzen van morgen nog niet binnen, dan is origin gisteren en toont de site één dag minder vooruit.

De functie `run` onderaan is het hele verhaal in volgorde; de functies erboven zijn de stappen.
"""

from __future__ import annotations

import logging
import time
from datetime import date, timedelta

import joblib
import numpy as np
import pandas as pd

from stroomprijsvoorspeller.config import Config
from stroomprijsvoorspeller.evaluation import blocks
from stroomprijsvoorspeller.evaluation.compare import FEATURES_BESTAND, laad_features
from stroomprijsvoorspeller.evaluation.rolling import run_rolling
from stroomprijsvoorspeller.model import operational
from stroomprijsvoorspeller.model.calibration import pas_aci_toe, pas_conformal_toe
from stroomprijsvoorspeller.pipeline import archive, site_export
from stroomprijsvoorspeller.processing import dataset
from stroomprijsvoorspeller.processing.features import DOEL, PRIJS, bouw_features, origins_in_bereik
from stroomprijsvoorspeller.processing.prices import naar_uur
from stroomprijsvoorspeller.sources import energy_charts, energyzero, entsoe, open_meteo
from stroomprijsvoorspeller.sources.http import BronNietBereikbaar
from stroomprijsvoorspeller.timeutil import (
    MIN_UREN_PER_DAG,
    TZ,
    local_date,
    local_day_bounds,
    local_hour_range,
    publication_cutoff,
    utc_now,
)

log = logging.getLogger(__name__)

FEATURES_HERBOUW_DAGEN = 9   # doeluren van D+2..D+7 worden tot 8 dagen na D bekend; 9 voor de zekerheid
KALIBRATIE_HISTORIE_DAGEN = 120   # zoveel voorspelmomenten terug wordt de kalibratie elke run doorgerekend (besluit 51)
INHAAL_MINUTEN_NA_PUBLICATIE = 15   # een inhaalrun krijgt als tijdstip: publicatiemoment van die dag plus een kwartier
TERUGVAL_MAX_DAGEN = 7   # zo ver terug vult de terugvalbron hoogstens aan; oudere gaten blijven werk voor de hoofdbron
WEER_MAX_OUD_UREN = 48   # zo oud mag de bewaarde weersverwachting zijn om er een hoofdrun mee te draaien (besluit 86)
ENERGYZERO_WACHT_UREN = 2   # zo lang na het publicatiemoment wacht het laatste redmiddel op de andere bronnen


# ---------- voorspelmoment en soort run ----------

def laatste_bekende_dag(prijzen: pd.DataFrame) -> date:
    """Laatste lokale dag waarvoor (vrijwel) alle uurprijzen bekend zijn."""
    if prijzen.empty:
        raise RuntimeError("geen prijsdata in data/raw; draai eerst `epv fetch`")
    bekend = prijzen.dropna(subset=[PRIJS])
    uren_per_dag = pd.Series(1, index=local_date(pd.DatetimeIndex(bekend["time_utc"]))).groupby(level=0).sum()
    volledig = uren_per_dag[uren_per_dag >= MIN_UREN_PER_DAG]
    if volledig.empty:
        raise RuntimeError("geen enkele dag met (vrijwel) alle uurprijzen in data/raw")
    return volledig.index.max()


def bepaal_origin(prijzen: pd.DataFrame, vandaag: date) -> date:
    """Voorspelmoment: de dag waarop de laatst bekende dag bekend werd (laatst bekende dag - 1), nooit later dan vandaag."""
    return min(laatste_bekende_dag(prijzen) - timedelta(days=1), vandaag)


def verwachte_dag(cfg: Config, nu: pd.Timestamp) -> date:
    """Laatste lokale dag waarvan de day-ahead prijzen op `nu` gepubliceerd horen te zijn: morgen vanaf het
    publicatiemoment, daarvoor vandaag."""
    vandaag = nu.tz_convert(TZ).date()
    na_publicatie = nu >= publication_cutoff(vandaag, cfg.publicatie_uur_lokaal)
    return vandaag + timedelta(days=1) if na_publicatie else vandaag


def _naam(bron) -> str:
    return bron.__name__.rsplit(".", 1)[-1]


def hoofdbron(cfg: Config):
    """De bron die de prijzen in de regel levert en bij een verschil altijd wint: ENTSO-E (besluit 83), of
    Energy-Charts als dat in de config staat. Zonder `ENTSOE_TOKEN` neemt Energy-Charts het over, zodat een run
    zonder token (bijvoorbeeld op een andere computer) gewoon blijft werken."""
    if cfg.prijsbron == "entsoe":
        if cfg.biedzone in entsoe.EIC and entsoe.beschikbaar():
            return entsoe
        log.warning("prijsbron entsoe gekozen maar ENTSOE_TOKEN ontbreekt: Energy-Charts neemt het over")
    return energy_charts


def _terugvalbronnen(cfg: Config, doel: date, nu: pd.Timestamp, hoofd) -> list:
    """De terugvalbronnen die nu aan de beurt zijn, in volgorde: eerst de andere van ENTSO-E en Energy-Charts, dan
    EnergyZero.

    ENTSO-E doet alleen mee met `ENTSOE_TOKEN`. EnergyZero is het laatste redmiddel: het levert alleen uurprijzen en
    komt pas in beeld als de dag `ENERGYZERO_WACHT_UREN` na het publicatiemoment nog ontbreekt. Zo krijgen de
    andere bronnen op een gewone dag de tijd om de kwartierprijzen zelf te leveren.
    """
    bronnen = []
    if hoofd is not entsoe and cfg.biedzone in entsoe.EIC and entsoe.beschikbaar():
        bronnen.append(entsoe)
    if hoofd is not energy_charts:
        bronnen.append(energy_charts)
    gepubliceerd = publication_cutoff(doel - timedelta(days=1), cfg.publicatie_uur_lokaal)
    if cfg.biedzone == "NL" and nu >= gepubliceerd + pd.Timedelta(hours=ENERGYZERO_WACHT_UREN):
        bronnen.append(energyzero)
    return bronnen


def vul_prijzen_aan(cfg: Config, ruw: pd.DataFrame, laatste: date, doel: date, nu: pd.Timestamp,
                    hoofd=energy_charts) -> str | None:
    """Vult de dagen na `laatste` tot en met `doel` aan uit de terugvalbronnen. Geeft de bron terug die als laatste
    iets toevoegde ("entsoe", "energy_charts" of "energyzero"), of None als er niets bij kwam.

    Waar de hoofdbron al een waarde heeft blijft die staan, en zodra de hoofdbron de dag later zelf levert,
    overschrijft die de aanvulling weer (`update_prices` haalt de laatste dagen steeds opnieuw op). Een haperende
    terugvalbron is nooit een fout van de run: dan is de volgende bron aan de beurt.
    """
    eerste = max(laatste + timedelta(days=1), doel - timedelta(days=TERUGVAL_MAX_DAGEN - 1))
    start, einde = local_day_bounds(eerste)[0], local_day_bounds(doel)[1]
    gebruikt = None
    for bron in _terugvalbronnen(cfg, doel, nu, hoofd):
        naam = _naam(bron)
        try:
            nieuw = bron.fetch_prices(start, einde, bzn=cfg.biedzone)
        except Exception as fout:  # noqa: BLE001 - zie de docstring: de terugval mag de run nooit slechter maken
            log.warning("terugval naar %s mislukt: %s", naam, fout)
            continue
        nieuw = nieuw.dropna(subset=[PRIJS])
        binnen = (nieuw["time_utc"] >= start) & (nieuw["time_utc"] < einde)
        nieuw = nieuw[binnen & ~nieuw["time_utc"].isin(ruw["time_utc"])]
        if nieuw.empty:
            log.info("%s heeft ook geen nieuwe prijzen voor %s t/m %s", naam, eerste, doel)
            continue
        ruw = pd.concat([ruw, nieuw], ignore_index=True).sort_values("time_utc").reset_index(drop=True)
        ruw.to_parquet(cfg.raw_dir / energy_charts.RUW_BESTAND, index=False)
        log.info("prijzen aangevuld uit %s: %d rijen, %s .. %s", naam, len(nieuw),
                 nieuw["time_utc"].min(), nieuw["time_utc"].max())
        gebruikt = naam
        if laatste_bekende_dag(naar_uur(ruw)) >= doel:
            break
    return gebruikt


def werk_prijzen_bij(cfg: Config, nu: pd.Timestamp | None = None) -> str:
    """Haalt de prijzen op bij de hoofdbron en valt terug op de andere bronnen als daar iets ontbreekt (besluit 81,
    82 en 83). De volgorde is ENTSO-E, Energy-Charts, EnergyZero; staat Energy-Charts als hoofdbron in de config,
    dan wisselen de eerste twee van plaats.

    Terugval is aan de orde als de hoofdbron niet antwoordt of iets onleesbaars geeft, of als een dag ontbreekt die
    al gepubliceerd hoort te zijn (`verwachte_dag`). Geeft terug waar de nieuwste prijzen vandaan komen: "entsoe",
    "energy_charts" of "energyzero". Heeft geen enkele bron de dag, dan blijft een fout van de hoofdbron een fout,
    en laat een dag die nog niet binnen is de run met de bekende prijzen doorgaan.
    """
    nu = nu or utc_now()
    hoofd = hoofdbron(cfg)
    fout: Exception | None = None
    try:
        # `update_prices` beheert het ruwe bestand; `haal` bepaalt bij welke bron de prijzen vandaan komen
        energy_charts.update_prices(cfg.raw_dir, cfg.data_start, bzn=cfg.biedzone, haal=hoofd.fetch_prices)
    except Exception as e:  # noqa: BLE001 - ook een onleesbaar antwoord is een reden voor terugval, geen eindpunt
        fout = e
        log.warning("%s leverde geen prijzen: %s", _naam(hoofd), e)
    ruw = energy_charts.lees_ruw(cfg.raw_dir)
    if ruw.empty:   # eerste keer ophalen: de hele historie komt van de hoofdbron, daar is geen terugval voor
        if fout:
            raise fout
        return _naam(hoofd)
    laatste, doel = laatste_bekende_dag(naar_uur(ruw)), verwachte_dag(cfg, nu)
    if laatste < doel:
        bron = vul_prijzen_aan(cfg, ruw, laatste, doel, nu, hoofd)
        if bron:
            return bron
        if fout:
            raise fout
    return _naam(hoofd)


def kies_type(cfg: Config, origin: date) -> str:
    """`auto`: hoofdrun als er voor dit voorspelmoment nog geen is, anders een verversing."""
    hoofdruns = archive.lees_runs(cfg, ("hoofd",))
    if hoofdruns.empty or pd.Timestamp(origin) not in set(hoofdruns["origin"]):
        return "hoofd"
    return "verversing"


def middag_beslissing(cfg: Config, origin: date, vandaag: date) -> str:
    """Rooster rond de day-ahead publicatie (besluit 54): de hoofdrun draait in de eerste poging waarin er voor het
    voorspelmoment nog geen hoofdrun is. Anders: overgeslagen.

    Het voorspelmoment mag gisteren zijn (besluit 86): GitHub start geplande runs soms uren te laat, dus een
    middagpoging kan na middernacht draaien, en een hoofdrun kan mislukt zijn. Dan haalt deze poging hem alsnog in.
    Bestaat de hoofdrun van gisteren al, dan zijn de prijzen voor morgen nog niet binnen en valt er niets te doen."""
    return "hoofd" if kies_type(cfg, origin) == "hoofd" else "overgeslagen"


# ---------- features en model ----------

def werk_features_bij(cfg: Config, tot: date, prijzen: pd.DataFrame, weer: pd.DataFrame) -> pd.DataFrame:
    """Herbouwt de featurematrix vanaf (laatste origin - 9 dagen) tot en met `tot` en plakt die aan het bestand.

    Zo krijgen recente rijen hun inmiddels bekende doelprijs, en worden gemiste dagen alsnog gebouwd.
    `prijzen` en `weer` zijn de zojuist gebouwde datasets (uurprijzen en previous-runs weer).
    """
    pad = cfg.processed_dir / FEATURES_BESTAND
    if pad.exists():
        bestaand = laad_features(cfg)
        start = bestaand["origin"].max().date() - timedelta(days=FEATURES_HERBOUW_DAGEN)
    else:
        bestaand = None
        start = pd.Timestamp(cfg.weer_start).date()
    laatste_weer = weer.index.max().tz_convert(cfg.tijdzone).date()
    einde = min(tot, laatste_weer)
    if einde < start:
        if bestaand is None:
            raise RuntimeError(f"geen weerdata vanaf {start} om features mee te bouwen; draai eerst `epv fetch`")
        log.info("features: niets bij te werken (weer t/m %s)", laatste_weer)
        return bestaand
    origins = origins_in_bereik(start, einde)
    nieuw = bouw_features(prijzen, weer, cfg, origins, horizon_dagen=cfg.backtest_horizon_dagen)
    if bestaand is None:
        nieuw.to_parquet(pad, index=False)
        log.info("features gebouwd: %d voorspelmomenten (%s .. %s), %d rijen", len(origins), start, einde, len(nieuw))
        return laad_features(cfg)   # teruglezen, zodat de kolomtypen gelijk zijn aan die van elke latere run
    features = pd.concat([bestaand[bestaand["origin"] < pd.Timestamp(start)], nieuw], ignore_index=True)
    features.to_parquet(pad, index=False)
    log.info("features bijgewerkt: %d voorspelmomenten herbouwd (%s .. %s), %d rijen totaal",
             len(origins), start, einde, len(features))
    return features


def laad_model(cfg: Config) -> dict | None:
    """Het bewaarde operationele model (zie `operational.train_en_bewaar`), of None als er nog geen is."""
    pad = operational.model_pad(cfg, cfg.operationele_methode)
    return joblib.load(pad) if pad.exists() else None


def model_is_oud(cfg: Config, bundel: dict | None, vandaag: date) -> bool:
    """Hertrainen is nodig als er geen model is, de methode in de config veranderd is, of het model te oud is."""
    if bundel is None or bundel.get("methode") != cfg.operationele_methode:
        return True
    return (vandaag - bundel["origin"]).days >= cfg.hertrain_elke_dagen


# ---------- voorspellen en kalibreren ----------

def voorspel_ruw(cfg: Config, bundel: dict, prijzen: pd.DataFrame, origin: date, weer_actueel: pd.DataFrame) -> pd.DataFrame:
    """Ruwe kwantielen plus de profiel-baseline voor alle horizonten vanaf `origin`, met de actuele weersverwachting."""
    f = bouw_features(prijzen, None, cfg, [origin], horizon_dagen=cfg.horizon_dagen, weer_actueel=weer_actueel)
    uit = operational.voorspel_kwantielen(bundel, f)
    uit["profiel_p50"] = f["prijs_profiel_uur_gem"].to_numpy()
    uit[DOEL] = np.nan
    return uit


def kalibreer(cfg: Config, ruw: pd.DataFrame, prijzen: pd.DataFrame, origin: date) -> pd.DataFrame:
    """Conformal-correctie plus ACI (besluit 40, 41) op de historie tot `origin`, toegepast op de nieuwe voorspelling.

    De hele historie wordt elke keer opnieuw doorgerekend, zodat er geen toestand tussen runs bewaard hoeft te worden
    (besluit 51). Uit de uitkomst gaan alleen de rijen van `origin` zelf mee.
    """
    methode = cfg.operationele_methode
    kolommen = ["methode", "origin", "time_utc", "horizon_dag", "p10", "p50", "p90", DOEL]
    hist = archive.historie(cfg, methode, prijzen, dagen=KALIBRATIE_HISTORIE_DAGEN, tot=origin)
    hist = hist[hist["methode"] == methode]
    samen = pd.concat([hist[kolommen], ruw.assign(methode=methode)[kolommen]], ignore_index=True)
    conformal = pas_conformal_toe(samen, cfg.kalibratie_venster_dagen)
    aci = pas_aci_toe(conformal, cfg.kalibratie_venster_dagen)
    eigen = aci[aci["origin"] == pd.Timestamp(origin)].set_index("time_utc").reindex(pd.DatetimeIndex(ruw["time_utc"]))
    uit = ruw.copy()
    uit["conformal_q"] = eigen["conformal_q"].to_numpy()
    uit["alpha_aci"] = eigen["alpha_aci"].to_numpy()
    uit["p10_kal"] = eigen["p10_aci"].to_numpy()
    uit["p90_kal"] = eigen["p90_aci"].to_numpy()
    return uit


def voeg_blokken_toe(df: pd.DataFrame) -> pd.DataFrame:
    """Per lokale doeldag het goedkoopste laad- en wasblok (beginuur) op basis van P50, met de standaardinstellingen."""
    uit = df.copy()
    tijden = pd.DatetimeIndex(uit["time_utc"])
    dag = local_date(tijden)
    uur = tijden.tz_convert(TZ).hour
    uit["laadblok_start"] = np.nan
    uit["wasblok_start"] = np.nan
    for d in pd.unique(dag):
        van_dag = (dag == d)
        p50 = uit.loc[van_dag, "p50"].to_numpy()
        if len(p50) < blocks.WASBLOK_UREN or np.isnan(p50).all():
            continue
        laad_start, _ = blocks.goedkoopste_blok(p50, blocks.LAADBLOK_UREN)
        was_start, _ = blocks.goedkoopste_blok(p50, blocks.WASBLOK_UREN)
        uit.loc[van_dag, "laadblok_start"] = int(uur[van_dag][laad_start])
        uit.loc[van_dag, "wasblok_start"] = int(uur[van_dag][was_start])
    return uit


def bekende_uren(prijzen: pd.DataFrame, origin: date, vandaag: date) -> pd.DataFrame:
    """Rijen voor vandaag t/m de laatst bekende dag: p10 = p50 = p90 = de echte prijs, bekend = True."""
    serie = prijzen.set_index("time_utc")[PRIJS]
    laatste = origin + timedelta(days=1)
    rijen = []
    for dag in origins_in_bereik(min(vandaag, laatste), laatste):
        uren = local_hour_range(dag)
        p = serie.reindex(uren).to_numpy()
        rijen.append(pd.DataFrame({
            "origin": pd.Timestamp(origin), "time_utc": uren, "horizon_dag": (dag - origin).days, "horizon_uren": np.nan,
            "p10": p, "p50": p, "p90": p, "p10_kal": p, "p90_kal": p, "conformal_q": 0.0, "alpha_aci": np.nan,
            "profiel_p50": np.nan, DOEL: p, "bekend": True,
        }))
    return pd.concat(rijen, ignore_index=True) if rijen else pd.DataFrame()


# ---------- inhaalruns ----------

def inhaalruns(cfg: Config, features: pd.DataFrame, prijzen: pd.DataFrame, tot: date) -> list[date]:
    """Rekent gemiste hoofdruns alsnog uit met de weersverwachting van toen (previous runs) en archiveert ze als `inhaal`."""
    methode = cfg.operationele_methode
    met_features = set(features["origin"])
    origins = [d for d in archive.ontbrekende_origins(cfg, methode, tot) if pd.Timestamp(d) in met_features]
    if not origins:
        return []
    log.info("inhaalruns voor %d gemiste voorspelmomenten (%s .. %s)", len(origins), origins[0], origins[-1])
    v = run_rolling(features, cfg, [methode, archive.PROFIEL], origins, kalibreren=False)
    if v.empty:
        log.warning("inhaalruns: geen voorspellingen (te weinig trainingsdata?)")
        return []
    model = v[v["methode"] == methode].drop(columns="methode")
    profiel = v[v["methode"] == archive.PROFIEL].set_index(["origin", "time_utc"])["p50"]
    gedaan = []
    for origin in origins:
        ruw = model[model["origin"] == pd.Timestamp(origin)].copy()
        if ruw.empty:
            continue
        publicatie = publication_cutoff(origin, cfg.publicatie_uur_lokaal)
        ruw["profiel_p50"] = profiel.reindex(pd.MultiIndex.from_frame(ruw[["origin", "time_utc"]])).to_numpy()
        ruw["horizon_uren"] = (pd.DatetimeIndex(ruw["time_utc"]) - publicatie) / pd.Timedelta(hours=1)
        ruw[DOEL] = np.nan   # bij het archiveren onbekend; de lezer vult de prijs in
        kal = voeg_blokken_toe(kalibreer(cfg, ruw, prijzen, origin))
        run_utc = publicatie + pd.Timedelta(minutes=INHAAL_MINUTEN_NA_PUBLICATIE)
        rijen = kal.assign(bekend=False, run_utc=run_utc, run_type="inhaal", model_getraind_utc=pd.NaT,
                           weer_uitgegeven_utc=pd.NaT, horizon_uren_run=kal["horizon_uren"])
        archive.schrijf_run(cfg, rijen, run_utc, "inhaal")
        archive.log_run(cfg, run_utc, "inhaal", origin, 0.0, "ok", "achteraf ingehaald")
        gedaan.append(origin)
    return gedaan


# ---------- de run zelf ----------

def _bereid_hoofdrun_voor(cfg: Config, prijzen: pd.DataFrame, origin: date, fetch: bool) -> tuple[dict, list[date]]:
    """Alles wat alleen de hoofdrun doet: historisch weer ophalen, datasets en features bijwerken, gemiste dagen
    inhalen en het model hertrainen als dat nodig is. Geeft het model en de ingehaalde voorspelmomenten terug."""
    if fetch:
        try:
            open_meteo.update_previous_runs(cfg)
        except BronNietBereikbaar as fout:
            # verder met het weer dat er al is: de laatste dagen krijgen hun features bij de volgende run (besluit 86)
            log.warning("historisch weer niet bij te werken: %s; verder met wat er is", fout)
    dataset.bouw_basis(cfg, prijzen)
    weer = dataset.bouw_weer(cfg)
    if weer is None:
        raise RuntimeError("geen historische weersverwachtingen in data/raw; draai eerst `epv fetch`")
    features = werk_features_bij(cfg, origin, prijzen, weer)
    ingehaald = inhaalruns(cfg, features, prijzen, origin)
    bundel = laad_model(cfg)
    if model_is_oud(cfg, bundel, origin):
        operational.train_en_bewaar(cfg, cfg.operationele_methode, origin)
        bundel = laad_model(cfg)
    return bundel, ingehaald


def _stel_run_samen(cfg: Config, bundel: dict, prijzen: pd.DataFrame, origin: date, nu: pd.Timestamp,
                    run_type: str) -> pd.DataFrame:
    """Voorspelt en kalibreert de onbekende dagen, zet de bekende uren ervoor en voegt de gegevens over de run toe.
    Het resultaat is wat in het archief komt en waar de site-JSON uit gemaakt wordt."""
    weer_actueel, weer_uitgegeven = operational.laad_actuele_verwachting(cfg)
    ruw = voorspel_ruw(cfg, bundel, prijzen, origin, weer_actueel)
    voorspeld = voeg_blokken_toe(kalibreer(cfg, ruw, prijzen, origin)).assign(bekend=False)
    bekend = bekende_uren(prijzen, origin, nu.tz_convert(TZ).date())
    alles = pd.concat([bekend, voorspeld], ignore_index=True).sort_values("time_utc").reset_index(drop=True)
    getraind_tot = bundel.get("train_tot")
    alles["run_utc"] = nu
    alles["run_type"] = run_type
    alles["model_getraind_utc"] = pd.Timestamp(getraind_tot).tz_convert("UTC") if getraind_tot is not None else pd.NaT
    alles["weer_uitgegeven_utc"] = weer_uitgegeven
    alles["horizon_uren_run"] = (pd.DatetimeIndex(alles["time_utc"]) - nu) / pd.Timedelta(hours=1)
    return alles


def oudste_bewaarde_verwachting(cfg: Config) -> pd.Timestamp | None:
    """Uitgiftemoment van de bewaarde weersverwachting: per punt de laatste, en daarvan de oudste. None als er voor
    een punt nog niets bewaard is."""
    momenten = []
    for punt in cfg.weerpunten:
        pad = open_meteo.forecast_bestand(cfg.raw_dir, punt.naam)
        if not pad.exists():
            return None
        uitgegeven = pd.to_datetime(pd.read_parquet(pad, columns=["uitgegeven_utc"])["uitgegeven_utc"], utc=True)
        if uitgegeven.empty:
            return None
        momenten.append(uitgegeven.max())
    return min(momenten) if momenten else None


def haal_weer_op(cfg: Config, rondes: int = 1, wacht_minuten: float = 20.0, slaap=time.sleep) -> bool:
    """Haalt de actuele weersverwachting op. Elke ronde doet een paar snelle pogingen (zie open_meteo); mislukt een
    ronde omdat de bron niet antwoordt, dan wachten we `wacht_minuten` en proberen het opnieuw, hoogstens `rondes`
    keer (besluit 78). Geeft False terug als het na alle rondes niet gelukt is."""
    for ronde in range(1, rondes + 1):
        try:
            open_meteo.store_forecasts(cfg)
            return True
        except BronNietBereikbaar as fout:
            if ronde == rondes:
                log.warning("weerbron niet bereikbaar na %d ronde(n): %s", rondes, fout)
                return False
            log.warning("weerbron niet bereikbaar (ronde %d van %d): %s; over %.0f minuten opnieuw",
                        ronde, rondes, fout, wacht_minuten)
            slaap(wacht_minuten * 60)
    return False


def run(cfg: Config, run_type: str = "auto", nu: pd.Timestamp | None = None, fetch: bool = True,
        weer_rondes: int = 1, weer_wacht_minuten: float = 20.0) -> dict:
    """Voert een run uit en geeft een korte samenvatting terug. De uitkomst kan `overgeslagen` zijn: bij type `middag`
    als er niets nieuws is, en bij een verversing als de weerbron na `weer_rondes` rondes niet antwoordt. Dan is er
    niets gearchiveerd en niets voor de site geschreven."""
    t0 = time.time()
    nu = nu or utc_now()
    vandaag = nu.tz_convert(TZ).date()
    if fetch:
        werk_prijzen_bij(cfg, nu)
    prijzen = dataset.bouw_prijzen(cfg)
    log.info("prijzen bekend t/m %s", prijzen.dropna(subset=[PRIJS])["time_utc"].max().tz_convert(TZ))
    origin = bepaal_origin(prijzen, vandaag)

    if run_type == "auto":
        run_type = kies_type(cfg, origin)
    elif run_type == "middag":
        run_type = middag_beslissing(cfg, origin, vandaag)
        if run_type == "overgeslagen":
            reden = "prijzen voor morgen nog niet binnen" if origin < vandaag else "hoofdrun voor vandaag bestaat al"
            log.info("middagrun overgeslagen: %s (voorspelmoment %s)", reden, origin)
            archive.log_run(cfg, nu, "overgeslagen", origin, time.time() - t0, "overgeslagen", reden)
            return {"run_type": "overgeslagen", "origin": origin, "archief": None, "json": None, "ingehaald": [],
                    "duur_s": time.time() - t0, "model_getraind": None, "reden": reden}
    log.info("run %s, voorspelmoment %s (vandaag %s)", run_type, origin, vandaag)

    if run_type == "hoofd":
        bundel, ingehaald = _bereid_hoofdrun_voor(cfg, prijzen, origin, fetch)
    else:
        bundel, ingehaald = laad_model(cfg), []
        if bundel is None:
            raise RuntimeError("geen getraind model; draai eerst een hoofdrun (`epv daily --type hoofd`)")
    # De hoofdrun brengt de nieuwe prijzen naar de site en mag daarom niet stranden op de weerbron (besluit 86).
    # Is er een bewaarde verwachting van hoogstens twee dagen oud, dan doet hij één ronde en rekent anders daarmee;
    # een latere verversing haalt het nieuwe weer op. Zonder bruikbare verwachting wacht hij in rondes (besluit 78).
    weer_melding = ""
    if fetch:
        bewaard = oudste_bewaarde_verwachting(cfg)
        bruikbaar = bewaard is not None and (nu - bewaard) <= pd.Timedelta(hours=WEER_MAX_OUD_UREN)
        terugval = run_type == "hoofd" and bruikbaar
        if not haal_weer_op(cfg, 1 if terugval else weer_rondes, weer_wacht_minuten):
            reden = "weerbron niet bereikbaar"
            if run_type == "verversing":
                # een verversing zonder nieuw weer voegt niets toe: overslaan zonder fout, wel in het logboek
                archive.log_run(cfg, nu, run_type, origin, time.time() - t0, "geen_weer", reden)
                return {"run_type": "overgeslagen", "origin": origin, "archief": None, "json": None, "ingehaald": [],
                        "duur_s": time.time() - t0, "model_getraind": None, "reden": reden}
            if not terugval:
                # geen verwachting, of een van meer dan twee dagen oud: daar valt niet mee te voorspellen
                raise BronNietBereikbaar(f"{reden} en geen bruikbare bewaarde weersverwachting: de hoofdrun kan niet verder")
            weer_melding = f"{reden}: gerekend met de weersverwachting van {bewaard:%Y-%m-%d %H:%M} UTC"
            log.warning(weer_melding)

    alles = _stel_run_samen(cfg, bundel, prijzen, origin, nu, run_type)
    archief_pad = archive.schrijf_run(cfg, alles, nu, run_type)
    json_pad = site_export.schrijf_site(cfg, alles, prijzen, origin, nu, run_type, bundel)
    duur = time.time() - t0
    melding = "; ".join(m for m in (f"{len(ingehaald)} ingehaald" if ingehaald else "", weer_melding) if m)
    archive.log_run(cfg, nu, run_type, origin, duur, "ok", melding)
    log.info("run klaar in %.0f s: %s, %s", duur, archief_pad.name, json_pad)
    return {"run_type": run_type, "origin": origin, "archief": archief_pad, "json": json_pad, "ingehaald": ingehaald,
            "duur_s": duur, "model_getraind": bundel.get("origin")}
