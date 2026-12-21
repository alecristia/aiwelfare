---
# Hand-written prose for the environmental-footprint card, a triage estimate (D18). It replaces
# the US-only air-pollution card (maintainer, 2026-12-04). The D4 fields below (cruxes, kinds of
# work, not captured, limitations, and the two plain-language sections) are kept for the full
# card in phase 2, and the tests render them as a full card. No numbers here: every number on
# the card comes from the model and its claims.
id: environmental-footprint
title: "Environmental footprint: air pollution from AI's electricity"
kind: risk
stage: triage
group: systemic-risks          # International AI Safety Report category (D7)
one_line: >-
  Lives are lost to air pollution from the coal and gas plants that power AI data centres; the
  estimate is driven by how fast AI's electricity use grows.
scope_note: >-
  Air pollution from the electricity that AI uses in data centres, from power plants
  and backup generators. Climate damage from the same electricity, water use, chip
  manufacturing and the electricity used by AI outside data centres are not modelled.
full_card_would_add:
  - "Deaths per TWh of data-centre electricity by region (China, Europe and the rest of Asia, not only the US and a world average), weighted by where data centres are: the two variants used here probably understate the coal-heavy grids where much of the growth happens."
  - "Climate damage from the same electricity's greenhouse-gas emissions; most of the resulting deaths fall after 2031, but a full card would say how many fall inside the window."
  - "Ozone as well as fine particles in the global variant, and illness as well as deaths."
  - "Water use by data centres and their power plants, and pollution from manufacturing chips and servers."
  - "A projection of how much cleaner the world's grids get per TWh by 2031, replacing the grid-trend assumption."
neighbour_for_flip: null       # no neighbouring card is set yet

cruxes:                        # plain-language reading of each parameter's low and high end
  dc_case:
    high: data-centre electricity grows as in the IEA's **Lift-Off** case (fast AI uptake)
    low: data-centre electricity grows as in the IEA's **Headwinds** case (bottlenecks)
  rate_source:
    high: the **world-average** power sector, with its coal, is the right rate
    low: the **US** studies of data centres give the right rate for the world
  grid_trend_2031:
    high: grids get **no cleaner** per TWh by 2031
    low: grids get **much cleaner** per TWh by 2031
  energy_share:
    high: the **whole energy sector's** deaths belong to electricity
    low: only **coal-fired** energy's deaths belong to electricity
  pm_deaths_2017:
    high: fine particles kill at the **top** of the concentration-response range
    low: fine particles kill at the **bottom** of the concentration-response range
  us_study:
    high: the **GEOS-Chem** model (Chen et al.) is the right US study
    low: the **COBRA** model (Han et al.) is the right US study
  dalys_per_death:
    high: each air-pollution death costs **more** years of healthy life
    low: each air-pollution death costs **fewer** years of healthy life
  ai_share_2024:
    high: cooling and other overheads are attributed to AI **in proportion**
    low: only AI servers' own electricity counts, with **no** overhead

kinds_of_work:
  - slug: energy-efficient-ml
    name: More energy-efficient training and inference (hardware, models, serving)
    close_to_ml: "very"
    where: AI labs, chip makers, academia
  - slug: workload-scheduling
    name: Shifting AI workloads in time to cleaner hours
    close_to_ml: "yes"
    where: AI labs and cloud providers (scheduling and serving teams)
  - slug: health-informed-siting-and-load-shifting
    name: Health-informed siting of data centres and shifting load between regions
    close_to_ml: "partly"
    where: Cloud providers, academia (computing systems), grid operators
  - slug: clean-energy-procurement
    name: Clean-energy procurement for data centres
    close_to_ml: "no"
    where: Cloud providers, utilities
  - slug: cleaner-backup-generation
    name: Cleaner backup generation (newer-tier diesel, alternatives to diesel)
    close_to_ml: "no"
    where: Data-centre operators, air regulators
  - slug: health-impact-reporting
    name: Reporting air pollutants and health impacts alongside energy use
    close_to_ml: "no"
    where: AI companies' sustainability teams, regulators

not_captured:
  - slug: climate
    text: Climate damage from the same electricity's greenhouse-gas emissions
  - slug: morbidity
    text: Asthma symptoms and other illness, which the DALY conversion treats as small
  - slug: near-facility-and-equity
    text: Local exposure near facilities, and who bears it
  - slug: water
    text: Water drawn by data centres and their power plants
  - slug: after-2031
    text: Anything after 2031

limitations:
  - Neither variant is measured for data-centre electricity worldwide. One is the world's average power sector; the other applies US studies of data centres to the world.
  - The global variant counts fine particles only, not ozone, and its energy sector is wider than electricity (it also counts fuel production, flaring and fires); it is from 2017.
  - AI's share of data-centre electricity is proxied by accelerated servers, which the IEA calls a second-best approach.
  - The IEA's cases have no likelihoods; the model spreads futures evenly between the lowest and highest.
  - How much cleaner grids get by 2031 is an assumption.
---

## In short

AI runs in data centres, and the electricity they use comes partly from coal and gas plants, and
from backup generators, whose fine particles cause premature deaths downwind. This card
multiplies the electricity AI adds by the deaths each unit of electricity causes. The
electricity comes from the International Energy Agency's projections. The deaths per unit come
from two views, used in equal shares: the world's average power sector, and three US studies of
data centres applied to the world. The toll is spread thinly over many people and is not a rare
event, so the range is narrow by the standards of this project. Our estimate is driven mostly by
how fast AI's electricity use grows; next, which view of deaths per unit is right. Climate
damage from the same electricity, water use, chip manufacturing and the electricity AI uses
outside data centres are not counted.

## Is this big?

The harm is spread over many people downwind of power plants, a little at a time, rather than
coming from rare events. Most of the uncertainty is about how fast data-centre electricity
grows and how dirty the electricity is, not about whether harm happens at all.

## Which AI does it come from?

Electricity use is not yet split by how models are accessed. Training and serving of large
models run in large data centres whichever way their weights are distributed.
