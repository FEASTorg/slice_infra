# Several Slices on one Loaf

What to add up and what to expect before you put a stack together: 12 V, bus addresses, the I²C
bus, and what a stop does and does not do. The slot itself is in
[Slice Interface 1](slice-interface-1.md).

It covers the 40 Slices and Loaf_x004 on main at 2026-12-24. **No stack has been powered to check
these figures.** *Calculated* means worked out from a board file, a README rating or a datasheet.
*Estimated* means that at least one input is my assumption.

## Before you switch on

1. Add up the 12 V currents: [Power](#power).
2. Give every bus device its own address: [Addresses](#addresses).
3. Join the controller through a level shifter, fit at most eight Slices, and run the bus at 50 kHz:
   [The I²C bus](#the-ic-bus).
4. **Never insert or remove a Slice with the Loaf powered.** The bulk capacitors of some Slices
   charge with no soft start and pull the 12 V down (estimated: to between 9 and
   10 V for Slice_BUCK or Slice_STEP). Set Slice_DCMT's S1 and S2 and Slice_STEP's J5 with the supply off too.
5. Switch the Loaf on with the stop pressed. Check every status LED, then release the stop. Some
   loads start at once: [What a stop does](#what-a-stop-does).
6. Use **one USB cable per stack**, from a laptop on battery or through an isolator. Each cable
   joins the PC's ground to the Loaf's, so a second one, or a mains-powered PC, makes another
   path for motor and heater current. **USB only while the Loaf is on:** plug it in after you switch
   the Loaf on, and unplug it before you switch the Loaf off. A board's first power-up page may do it
   the other way round once, to measure the +5V. With the Loaf off, USB in most Slices puts about
   [4 V on the bus](slice-interface-1.md#power). Today's boards wait for the 12 V. On a board made
   from older files +5V can pass 6 V when the 12 V comes back
   ([why, and how to tell](formats.md#the-cores-5-v-buck)).
   Slice_BUCK, Slice_LEPD, Slice_RLAY, Slice_SERV and Slice_THRM_31856 take commands or give
   readings over USB only. With two of them in a stack, put an isolator in every cable but one.
7. **Wire a load that must stop to a relay's NO contact, never to NC.** A stop releases the relays,
   and that closes NC.
8. **Try the stop before each run.** Press it while an output is on, and see that the output goes
   off, not only that the LEDs turn red. Why this matters:
   [What a stop cannot do](#what-a-stop-cannot-do).

## Power

Loaf_x004 takes 10.8 to 13.2 V. **It carries 6 A in total, for itself and every Loaf chained
from it, and 5 A through any one chain connector** (its README).

To check a stack:

1. Add the *worst* figures of all its Slices. At or under 6 A, it is fine.
2. Over 6 A, move the big loads to their own supplies (Slice_STEP, Slice_DCMT, Slice_SERV,
   Slice_IOCT), or make sure that they never run together.
3. For chained Loaves, add up the Slices behind each chain connector: at most 5 A.

The *typical* figure is estimated for every Slice, and does not replace the check. **Do not count
on a fuse:** the Loaf's F1 is rated 8 A and can carry more than 6 A without opening. There is no
fuse per slot, and no Slice has one for its whole 12 V input.

| Slice | Typical, A | Worst, A | Basis of the worst case |
| --- | --- | --- | --- |
| Slice_DCMT | 1.03 | 3.10 | calculated: S1 and S2 at `BUS`, 1.5 A for each motor. Both at `EXT`: 0.1 A |
| Slice_STEP | 1.23 | 3.05 | calculated: J5 at `12V`, whose shunt is rated 3 A. J5 at `CUSTOM`: 0.04 A |
| Slice_BUCK | 1.01 | 3.04 | calculated: 3 A out at 100 % duty |
| Slice_IOCT | 0.37 | 2.06 | calculated: JP1 on the bus, 2 A of field loads. JP1 on VFIELD: 0.06 A |
| Slice_USBP | 0.52 | 1.35 | calculated: four ports in use; 1.0 A at 4 × 500 mA |
| Slice_SERV | 0.32 | 1.34 | calculated: 2 A of servo current from the bus. External servo supply: 0.04 A |
| Slice_STPC | 0.17 | 0.96 | calculated: 2.03 A on its +5V, encoders and AUX header included; the motors have their own supply |
| Slice_IAQM | 0.46 | 0.59 | calculated: gas sensor heaters, on as soon as the Loaf is |
| Slice_FPSG | 0.32 | 0.58 | calculated: 400 mA of bridge excitation |
| Slice_IOAC | 0.12 | 0.20 | calculated: the limit in its README |
| Slice_LEPD | 0.07 | 0.19 | calculated: four LEDs at 100 % |
| Slice_LVAI | 0.04 | 0.19 | calculated: 300 mA of sensors on J6-J8 |
| Slice_RLAY | 0.09 | 0.19 | calculated: four relay coils |
| Slice_THRM_31855 | 0.02 | 0.16 | calculated: 240 mA on its +3V3, with a device on J1 |
| Slice_THRM_31856 | 0.02 | 0.16 | calculated: 240 mA on its +3V3, with a device on J1 |
| Slice_LOAD | 0.08 | 0.15 | calculated: 100 mA of load cells |
| Slice_RLHT | 0.09 | 0.12 | estimated: two relay coils |
| Slice_AOEM | 0.16 | 0.23 | estimated from the parts |
| Slice_ACAR_L2L | 0.09 | 0.13 | estimated from the parts |
| Slice_VCDC | 0.05 | 0.12 | estimated from the parts |
| Slice_ACAR_S2L | 0.05 | 0.08 | estimated from the parts |
| Slice_THMX | 0.04 | 0.08 | estimated from the parts |
| Slice_AQEC, Slice_AQOR, Slice_AQPH, Slice_GDHB, Slice_HEAT, Slice_RTDM, Slice_VCAC | 0.02 | 0.04 | estimated from the parts |
| Slice_AQDO, Slice_SOLR | 0.01 | 0.04 | estimated from the parts |

- **Prototype boards** take 0.01 A and what you connect. At the most, Slice_PRTO_CONN_S2L
  and Slice_PRTO_THTA_S2L take 2.15 A: 1.2 A from their fused +12V pins (their README), and 2 A of
  +5V, which is 0.95 A at 12 V. Slice_PRTO_THT_S2L and Slice_PRTO_SMT_S2L have no +12V pins and
  take 0.95 A (estimated).
- **Templates** take 0.01 to 0.04 A, and what you add.
- **A 4-pin I²C connector with +5V** (Slice_HEAT, Slice_IAQM, Slice_LVAI, Slice_RLAY) has no rating.
  Add about half the 5 V current of what you plug in.

| Example | Typical, A | Worst, A |
| --- | --- | --- |
| Slice_STEP, Slice_BUCK, Slice_SERV and Slice_DCMT, all from the bus | 3.6 | **10.5** |
| Slice_AQPH, Slice_AQEC, Slice_HEAT and Slice_USBP | 0.6 | 1.5 |
| Slice_IAQM, Slice_FPSG, Slice_LOAD and Slice_USBP | 1.4 | 2.7 |

**Two Slices need more than the Loaf's lowest voltage.** Slice_IOAC needs 11.6 V to give 10 V into
5 kΩ, or 11.0 V into 10 kΩ (calculated). Slice_FPSG needs about 10.35 V at the Slice for its 10 V
excitation (estimated).

**There is no limit per slot, only the 6 A in total.** Any two of Slice_DCMT, Slice_STEP and
Slice_BUCK at their worst pass it. The most that one Slice takes is 3.1 A, over two +12V contacts
whose maker rates each at 3 A.

## Addresses

Two devices with one address answer together, and the reply is wrong. These are the defaults
(firmware's `I2C_ADR`, the parts' straps, Atlas Scientific's data sheets):

| Address | Device | Note |
| --- | --- | --- |
| 17 (0x11) | Slice_VCDC | new default. **Firmware from before it answers at 18** |
| 18 (0x12) | Slice_THRM_31855 | collides with a Slice_VCDC that has older firmware |
| 19 (0x13) | Slice_RLHT | G1 and G2 boards; no firmware for G3 yet |
| 20 (0x14) | Slice_STEP | its reply holds no data, and no bus command reaches a motor |
| 21 (0x15) | Slice_DCMT | |
| 22 (0x16) | Slice_HEAT | new default. **Firmware from before it answers at 6 (0x06),** which I²C reserves, so a bus scan may skip it |
| 23 (0x17) | Slice_LVAI | acknowledges, sends no data |
| 0x52, 0x77 | Slice_IAQM's ENS160 and BME280 | on the slot bus as delivered (JP1, JP2 at 1-2). **Two Slice_IAQM collide:** set JP1 and JP2 to 2-3 |
| 0x61 to 0x6F, 0x70 | EZO circuits on Slice_ACAR_S2L and Slice_ACAR_L2L | on the slot bus only at `3V3 I2C`, which a 5 V bus rules out. Two of one kind collide: give each its own address with `I2C,n` first |
| 0x64, 0x65, 0x66, 0x67 | OEM modules on Slice_AOEM: EC, pH, ORP, DO | on the slot bus only with JP1 and JP2 at BUS, which is not the delivered state. **EC collides with an EZO-EC, ORP with an EZO-RTD, DO with an EZO-PMP** |

EZO defaults: DO 0x61, ORP 0x62, pH 0x63, EC 0x64, RTD 0x66, PMP 0x67, FLO 0x68, CO2 0x69, PRS 0x6A,
O2 0x6C, PMP-L 0x6D, HUM 0x6F, RGB 0x70.

**The Loaf cannot reach every Slice.** The sketches of Slice_BUCK, Slice_LEPD, Slice_RLAY,
Slice_SERV and Slice_THRM_31856 work over USB only and never join the bus. The same goes for the bench
test sketches of 21 more Slices: none has an address. Slice_FPSG, Slice_STPC and the five templates
have no firmware on main.

To change an address, edit `I2C_ADR` in the sketch. In Slice_DCMT, Slice_RLHT and Slice_THRM_31855
a build flag, `-DI2C_ADR=<n>`, does it too.

**A controller that still uses the old numbers does not find a Slice with the new firmware.** Change both
together, and check with a bus scan.

## The I²C bus

- **Wire the controller through a level shifter: the bus is at 5 V.** This is the only supported
  wiring, for a Raspberry Pi the [BSS138 shifter](https://github.com/feastorg/Loaf_x004/blob/main/docs/controller-wiring/index.md).
  A Pi wired straight to the Loaf gives 3.3 V, and a Nano is only sure to read HIGH from 3.5 V.
- **Run it at 50 kHz.** On a Raspberry Pi 4 it was the only rate that ran clean, with the core clock
  pinned: 66 kHz and up lost data (CRUMBS'
  [platform setup](https://github.com/feastorg/CRUMBS/blob/main/docs/platform-setup.md#the-ic-bus)).
- **Fit at most eight Slices.** Eight of the heaviest pass the 400 pF that I²C allows.
- **No cable on a 4-pin I²C connector that has no translator:** Slice_ACAR_L2L, Slice_ACAR_S2L,
  Slice_HEAT, Slice_IAQM, Slice_LVAI and Slice_RLAY. It is on the slot bus, and its capacitance adds
  to the figures here.

| Slices | Capacitance, typical / heaviest | Rise to 3.5 V through a shifter, typical / heaviest |
| --- | --- | --- |
| 4 | 185 / 305 pF | 1.3 / 2.1 µs |
| 8 | 300 / 464 pF | 2.1 / 3.2 µs |

All estimated, with 0.1 to 0.15 pF per mm of track and 70 pF for the cable and shifter. The rise is
without the Nanos' own pull-ups. I²C allows 1.0 µs at 100 kHz.

**Pull-down budget.** Whatever holds a line LOW sinks the current of every pull-up on it. An
ATmega328P is specified for 3 mA at 0.4 V. Calculated, at nominal values:

- The Pi and the shifter take 2.36 mA (10 kΩ to 5 V, 1.8 kΩ and 10 kΩ to 3.3 V). That leaves 0.64 mA
  for the Slices: two 10 kΩ Slices, or one 4.7 kΩ Slice.
- A 10 kΩ Slice takes 0.29 mA and a 4.7 kΩ Slice 0.62 mA. Which is which is in
  [Logic levels and pull-ups](slice-interface-1.md#logic-levels-and-pull-ups).
- A Nano whose sketch starts I²C also pulls each line up inside the chip: about 0.13 mA each
  (estimated, 35 kΩ). Eight take 1.05 mA, which is more than the shifter leaves.
- Over the budget, a LOW is no longer sure to be low enough. Expect errors, not damage.

### A line that stays LOW

No slot has a reset line, and an e-stop resets nothing. What a controller should do:

1. After three failed transfers in a row, send nine clocks on SCL and a stop condition. That frees an
   SDA held LOW.
2. If it still fails, report it, and treat every Slice as out of reach.
3. A held SCL clears only when the Slice that holds it resets. Every sketch has a hardware
   watchdog of 250 ms to 1 s, but Slice_IAQM's has 4 s. Wait 5 s and try again.
4. Then ask for the Loaf's power to be switched off and on.

### One dead Slice stops the bus

If a Nano Slice loses its own 5 V while the Loaf is on, its Nano holds SDA and SCL near 0.6 to 1 V,
and no one can use the bus (estimated). The stop line is not affected: the e-stop buffer of a dead
Slice lets go of it.

**A board made from older files, [without a buffer](firmware.md#older-boards-without-a-buffer), also
blurs the stop.** When it loses its 5 V, it pulls the line from 4.6 V to about 2.7 V with eight
Slices. That is too low to be sure of restarting a stopped Slice, and neither HIGH nor LOW for
another board without a buffer: some Slices may stop while others run. Pressing the stop still
pulls the line LOW.

If the bus is dead, or only some status LEDs show red:

1. Press the stop, and do not release it until the fault is found.
2. Look for a Slice whose status LED is dark, and note which one. A Slice without firmware is
   always dark: look for the power LED on its Nano or Nucleo instead. A Pico has none, so a dark
   Pico Slice is not proof: go to step 4 if taking it out does not help.
3. Switch the Loaf off and take that Slice out.
4. No dark LED? Switch off, take out half the Slices, switch on with the stop still pressed, and
   look again.

## What a stop does

A stop is a signal that each Slice acts on. **It does not remove the 12 V,** or a Slice's own motor,
heater or field supply. How the line is wired is in
[E-stop polarity](firmware.md#e-stop-polarity). This table is calculated from the board files, the
READMEs and the sketches:

| Slice | After a stop | At power-up, or when the stop is released |
| --- | --- | --- |
| Slice_STEP | drivers off: **no holding torque,** so a raised load can fall | **all four motors are energised at once, by hardware.** They hold; they do not step |
| Slice_RLAY | relays off, so a load on NC **turns on** | relays stay off until a command |
| Slice_SERV | servo supply and signals off, so no holding force | the servo supply returns by hardware; a servo moves only on a new `SET` |
| Slice_IOAC | analog outputs 0 V, digital outputs open | the outputs return by themselves if the sketch still holds their enables high |
| Slice_USBP | all ports off | a port returns by itself if the Nano still holds its pin high |
| Slice_IOCT, Slice_GDHB | outputs off; motor not driven | an output returns by itself if the Nano still holds its pins high |
| Slice_DCMT | PWM held low, so the motors are not driven; a held load can drop | off until a new command |
| Slice_STPC | drivers off, external axes disabled: **no holding torque**. The motor supply stays on | the drivers come back by themselves if the Pico still holds DRV_EN high |
| Slice_RLHT | both relays open and the triac gate is off, so the heater is off; **the mains terminals stay live** | off until the Nano raises HTR_EN. There is no firmware for the G3 board yet |
| Slice_HEAT | heaters off, latched | off until cleared and given a new target |
| Slice_BUCK, Slice_LEPD | output off | off until a new command |
| Slice_SOLR | charging stops; **VSYS stays live** from the battery | charging starts again by itself |
| Slice_IAQM | **gas sensor heaters stay on** | the heaters start with the Loaf, about 0.4 A |
| Slice_FPSG | **bridge excitation stays on** | on with the Loaf |
| Slice_AQEC | **the probe stays driven** | driven from power-up |

**On 27 Slices the stop does nothing by hardware.** Pin 6 only reaches a pin of the
microcontroller, on most of them through a buffer that gates nothing, so a sketch must act on it.
The other 13 are Slice_SOLR and the twelve that [E-stop polarity](firmware.md#e-stop-polarity) names
with outputs gated in hardware. An EZO pump on Slice_ACAR_S2L or Slice_ACAR_L2L keeps dosing.

**A crashed controller does not stop the stack.** A Raspberry Pi that hangs still has power, and its
5 V holds the line at run. Slice_HEAT goes on heating to its last target. Slice_DCMT and Slice_RLHT
can stop by themselves when the controller goes quiet, but only after it has armed that
[command watchdog](firmware.md#command-watchdog). Without its commands-only flag, a logger that reads
them keeps them on. If your controller must be able to stop the stack, let it pull the line LOW
through an open-drain transistor, as the
[wiring page](https://github.com/feastorg/Loaf_x004/blob/main/docs/controller-wiring/index.md#e-stop)
shows.

The rule is that such a Slice switches its outputs off by itself after 10 s without a command or a
keep-alive. Reading does not count, so a logger cannot keep it on.
[Only two have the timer yet](firmware.md#a-slice-that-heats-moves-or-switches-a-load), so do not
count on it.

### What a stop cannot do

**One chip per Slice carries the stop:** the buffer behind pin 6. If its output is stuck at run, the
hardware does not cut the outputs. The sketch reads the same signal, so it sees no stop either: the
status LED stays green, and no message comes. The other Slices still stop.

There is no second path for now. Two things cover it, and both are needed:

- [Try the stop before each run](#before-you-switch-on).
- **Give each heater an external thermal cut-off** that opens its supply without any Slice.

**These boards are not certified safety equipment.** Do not rely on their stop where its failure could
injure someone.

## INT and SYNC

The rule is in [Slice Interface 1](slice-interface-1.md#int-and-sync): a Slice only pulls INT LOW, the
controller's side pulls it up, and only the controller drives SYNC.

Nothing uses them yet, and nothing pulls INT up by default. On the 34 Nano Slices both go to D3 and D4
with no series resistor. **A sketch that breaks the rule can damage a pin:** two outputs that drive
against each other could pass about 100 mA (estimated), and an ATmega328P pin is rated 40 mA.
