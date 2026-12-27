# Origin and citation

BREAD began as an open-source hardware project published on the Open Science
Framework (OSF) by Shane Oberloier, Nicholas G. Whisman, Finn Hafting and
Joshua M. Pearce. The Slices and Loaves in `feastorg` continue those designs.

This page is the master citation for every BREADS-compatible repo. The
[table below](#osf-project) links each Slice and Loaf to its OSF page, if it
has one.

## How to cite BREAD

Cite the framework paper:

> Shane Oberloier, Nicholas G. Whisman, Finn Hafting, Joshua M. Pearce.
> Open source framework for a Broadly Expandable and Reconfigurable data
> acquisition and automation device (BREAD). *HardwareX* 15 (2023) e00467.
> <https://doi.org/10.1016/j.ohx.2023.e00467>

The paper's title expands the acronym in a different order from
[Terminology](spec/terminology.md). Quote the title as published.

## Related publications

- Shane Oberloier. *Open-Source TIG-Based Metal 3D-Printing*. PhD
  dissertation, Electrical Engineering, Michigan Technological University,
  2021. <https://doi.org/10.37099/mtu.dc.etdr/1301>. Chapter 3 is an early
  version of the HardwareX paper.
- Finn K. Hafting, Daniel Kulas, Etienne Michels, Sarvada Chipkar, Stefan
  Wisniewski, David Shonnard, Joshua M. Pearce. Modular Open-Source Design of
  Pyrolysis Reactor Monitoring and Control Electronics. *Electronics* 12(24)
  (2023) 4893. <https://doi.org/10.3390/electronics12244893>
- Finn K. Hafting, Alexander W. H. Chin, Jeff T. Hafting, Joshua M. Pearce.
  Moving the Open-Source Broadly Reconfigurable and Expandable Automation
  Device (BREAD) Towards a Supervisory Control and Data Acquisition (SCADA)
  System. *Technologies* 13(4) (2025) 125.
  <https://doi.org/10.3390/technologies13040125>
- Finn Keith Hafting. *The Rise of BREAD: Leveraging Open-Source Process
  Control*. MESc thesis, Electrical and Computer Engineering, The
  University of Western Ontario, 2024. Supervisor: Joshua M. Pearce.
  <https://hdl.handle.net/20.500.14721/36020>

## OSF project

The master project is **BREAD**, <https://osf.io/u2h4g/>. It holds the
framework README and an `okh-manifest.yml`. Slice and Loaf designs sit on OSF
pages that are either components of that project or separate projects linked
from it.

| OSF page | Title on OSF | Relation to u2h4g | `feastorg` repo |
| --- | --- | --- | --- |
| [6aw9m](https://osf.io/6aw9m/) | BREAD Slice - DC Motor Controller (SLC_DCMT) | linked | [Slice_DCMT](https://github.com/feastorg/Slice_DCMT) |
| [pf6gy](https://osf.io/pf6gy/) | BREAD Slice - Relay Heating Element Controller (SLC_RLHT) | component | [Slice_RLHT](https://github.com/feastorg/Slice_RLHT) |
| [q8nkc](https://osf.io/q8nkc/) | BREAD Slice - Stepper Motor Controller (SLC_STEP) | linked | [Slice_STEP](https://github.com/feastorg/Slice_STEP) |
| [d7vks](https://osf.io/d7vks/) | BREAD Slice - Servo Motor Controller (SLC_SERV) | linked | [Slice_SERV](https://github.com/feastorg/Slice_SERV) |
| [5vxws](https://osf.io/5vxws/) | BREAD Slice - 4 Channel Relay (SLC_RLAY) | linked | [Slice_RLAY](https://github.com/feastorg/Slice_RLAY) |
| [j9rh5](https://osf.io/j9rh5/) | BREAD Slice - USB Port (SLC_USBP) | linked | [Slice_USBP](https://github.com/feastorg/Slice_USBP) |
| [742ez](https://osf.io/742ez/) | BREAD Slice -- Analog Reader / FFT (SLC_LVAI) | linked | [Slice_LVAI](https://github.com/feastorg/Slice_LVAI) |
| [sfehu](https://osf.io/sfehu/) | BREAD Slice - Thermocouple Reader (SLC_THRM) | linked | [Slice_THRM_31855](https://github.com/feastorg/Slice_THRM_31855), [Slice_THRM_31856](https://github.com/feastorg/Slice_THRM_31856) |
| [9gm5h](https://osf.io/9gm5h/) | BREAD Slice - Field Solar Power (SLC_SOLR) | linked | [Slice_SOLR](https://github.com/feastorg/Slice_SOLR) |
| [m53fu](https://osf.io/m53fu/) | BREAD Slice-- Heating Element Controller (SLC_HEAT) | linked | [Slice_HEAT](https://github.com/feastorg/Slice_HEAT) |
| [2xpnu](https://osf.io/2xpnu/) | BREAD Slice -- Buck Converter / Analog Signal Generator (SLC_BUCK) | linked | [Slice_BUCK](https://github.com/feastorg/Slice_BUCK) |
| [zbg98](https://osf.io/zbg98/) | BREAD Slice - Bioreactor (SPECIALIZED) (SLC_PHDO) | component | [Slice_ACAR_S2L](https://github.com/feastorg/Slice_ACAR_S2L), [Slice_ACAR_L2L](https://github.com/feastorg/Slice_ACAR_L2L) |
| [v5327](https://osf.io/v5327/) | BREAD Slice - Template (SLC_TEMP) | component | [Slice_TEMP_NANO_S2L](https://github.com/feastorg/Slice_TEMP_NANO_S2L) |
| [7mk4w](https://osf.io/7mk4w/) | LOAF_x04 Backplane | component | [Loaf_x004](https://github.com/feastorg/Loaf_x004) |
| [nxrtm](https://osf.io/nxrtm/) | LOAF_ESPC - ESP32 Controller | component | [Ctrl_ESPT](https://github.com/feastorg/Ctrl_ESPT) |
| [a8nk5](https://osf.io/a8nk5/) | BREAD Slice - Audio Analysis (SLC_AAFT) | linked | none |
| [ajmbe](https://osf.io/ajmbe/) | BREAD Slice - +/- 10A Current Sensor (SLC_CR10) | linked | [Slice_VCDC](https://github.com/feastorg/Slice_VCDC) |
| [xe6cz](https://osf.io/xe6cz/) | BREAD Slice - +/- 20A Current Sensor (SLC_CR20) | linked | [Slice_VCDC](https://github.com/feastorg/Slice_VCDC) |
| [xpgf8](https://osf.io/xpgf8/) | BREAD Slice - +/- 40A Current Sensor (SLC_CR40) | linked | [Slice_VCDC](https://github.com/feastorg/Slice_VCDC) |
| [4mzs8](https://osf.io/4mzs8/) | BREAD Slice - Pump Control Board (Specialized) (SLC_PUMP) | linked | none |
| [x4yqj](https://osf.io/x4yqj/) | BREAD LOAF_x08 | component | [Loaf_x008](https://github.com/feastorg/Loaf_x008) |

All but one of these repos are tied to their OSF page by more than its title.

On 2026-12-13 ten held files byte-identical to a version on their page:
Loaf_x008 (22 files), Slice_RLAY (6), Slice_STEP (5), Slice_DCMT (4),
Slice_SERV (3), Slice_USBP (3), Slice_LVAI (1), Slice_VCDC (1), Loaf_x004 (1)
and Ctrl_ESPT (1). Loaf_x008 also holds x4yqj's file history, imported with its
OSF dates.

Others held such files earlier in their git history: Slice_HEAT (13),
Slice_BUCK (12), Slice_THRM_31855 (2), Slice_RLHT (1) and Slice_SOLR (1, a
datasheet).
Slice_THRM_31856 was split from Slice_THRM_31855 on 2025-09-24.

Slice_VCDC began as the 10 A current sensor, with ten files from ajmbe, and was
then a sensor for 10 A, 20 A or 40 A. Slice_VCAC was split from it on
2025-04-19.

Slice_RLHT is also tied by its four `archive/hw_archive/osf_*` snapshots, whose dates
are dates of pf6gy's file versions. The READMEs of Slice_ACAR_S2L and
Slice_ACAR_L2L say their circuits were re-entered from the board on zbg98.
Slice_TEMP_NANO_S2L is matched by title only.

LOAF_ESPC on OSF is Ctrl_ESPT here (named Loaf_ESPT until 2026-11-27).

Slices not named above have no OSF page that we know of. Other people have
published BREAD Slices on OSF as separate projects that u2h4g does not link;
they are not listed here.

## Licence of the OSF designs

The master project and most of the pages above carry the GNU General Public
License 3.0 on OSF. SLC_PUMP, SLC_HEAT and SLC_BUCK have no licence set on
their OSF pages. The HardwareX paper is open access under CC BY 4.0.

The hardware designs in the feastorg repositories are licensed CERN-OHL-S-2.0,
with the agreement of the original authors.
