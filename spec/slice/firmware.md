# Slice Firmware Conventions

What every BREADS Slice's firmware does the same way, whatever its function.
[`bread-slice-core`](https://github.com/feastorg/bread-slice-core) implements
it. Wire semantics (opcodes, refusals, the command watchdog) live in
[`bread-crumbs-contracts`](https://github.com/feastorg/bread-crumbs-contracts),
not here. How the firmware pieces depend on each other is in
[Firmware Layering](../firmware-layering.md).

Each rule below is what Slice_DCMT and Slice_RLHT do today, unless it is
marked **Not yet met**, which names the boards and libraries that fall short.

## Status LED

A Slice with the BREADS status LED (one WS2812B on D5, on Slice_ACAR_S2L and Slice_ACAR_L2L on D12)
shows:

| State | Colour |
| --- | --- |
| Booting, through the boot wait | blue |
| Running | green |
| E-stop held | red |
| A firmware hold: a command-watchdog trip, or a latched fault such as an over-temperature | amber |
| A stop that has not cut the power | red and amber in turn |

Red wins over amber: with the e-stop held and a trip latched, the LED is red.
Red means the hardware line needs attention; amber means the Slice is holding
on its own, and is cleared at the console or by the controller
(`CLEAR_WATCHDOG_TRIP`, `CLEAR_FAULTS`).

Red and amber in turn needs a board that measures its own output supply. Slice_SERV does it. Switch the
supplies off and do not use the board: a part of its stop has failed.

The LED is written only from the main loop, and only when its colour changes.

## E-stop Input

- **Sampling.** Sampled once per main-loop pass, not by interrupt. A single
  asserted sample asserts the stop. Release needs the line released
  continuously for the debounce time. The press count increments once per stop.
- **Boot.** For the first second after reset, the firmware samples the e-stop
  continuously. A line held at power-up is asserted before the first loop pass.
- **Loop bound.** No loop pass may block. The e-stop latency is one pass.
- **The pin is an input, with no pull-up, and nothing else.** Every Nano Slice has a buffer between
  the bus line and D2, so a sketch that drives D2 cannot hold the other Slices at run. **The buffer
  does not protect the Slice itself:** its sketch then reads its own output and misses a stop.
  Arduino's own examples do this: `ForLoopIteration` drives pins 2 to 7. Two kinds of board have no
  buffer, and there the pin reaches the line: the 3.3 V Slices (table below), and
  [older boards](#older-boards-without-a-buffer).
- **The e-stop pin has no default role in the SDK or the core.** A pin that the SDK or the Arduino
  core uses without being asked (serial, I2C, SPI, the on-board LED) can be driven by a sketch that
  never names it. On a Pico, GPIO0 is the default serial output: `stdio_init_all()` drives it. So
  the Pico templates read the e-stop on GPIO2. Slice_STPC uses all 26 GPIOs and reads it on GPIO1, the
  default serial input: the SDK never drives that pin, so it still reads the stop. If no free pin is
  left, use a default input, never a default output.
- **What a stop does** is defined per family and published in the contracts'
  `docs/capabilities.md`.

## E-stop Polarity

[Design Constraints](design-constraints.md) requires the interlock chain to be
wired so that "open state" means e-stop: a broken wire, an unplugged
connector or an unseated Slice must stop, not run. The e-stop line is bus
pin 6. To meet the rule:

- The chain sources the run level. +5V feeds the line through a 1 kOhm resistor
  and the chain's normally closed contacts in series. That holds the line at
  4.3 V against sixteen Slices' pull-downs, and anything that pulls the line LOW
  sinks only 5 mA. Never leave the resistor out: a stop that pulls LOW would then
  short the supply.
- Every Slice pulls the line to ground through 100 kOhm, so it reads LOW when
  any contact opens or the chain is unplugged. A pull-down on the Loaf cannot do
  this for a Slice that is unseated, or whose own connection is broken.
  A 5 V Slice fits 1 kOhm in series from pin 6 to a 74LVC1G17 buffer, with the
  100 kOhm to ground at the buffer's input, and 1 kOhm from the buffer to its MCU
  pin, as Slice_TEMP_NANO_S2L does. The sketch then cannot reach the line.
- A 3.3 V Slice (Pico, Nucleo) divides the line instead: a series resistor to
  the MCU pin and one from the pin to ground, summing to about 100 kOhm, so the
  line sees the same load. The 3.3 V templates fit 33 kOhm and 68 kOhm: at the
  4.3 V run level the pin sees 2.9 V, below its supply and above a CMOS
  input-high threshold of 0.7 × 3.3 V = 2.3 V (check the MCU's datasheet); with the line at a full 5 V it sees 3.4 V, which puts at most
  about 3 µA into the pin's clamp.
- A Slice asserts e-stop on LOW, as today, and fits no pull-up on the line, in
  hardware or firmware. Pull-ups in parallel (20 to 50 kOhm each inside an
  ATmega328P or ATmega4809) would hold an open line HIGH against the pull-downs.
- Anything else that stops the system, such as a controller, pulls the line
  LOW, as the contracts' `controller-compatibility.md` describes. It does so
  through an open-drain transistor, as Ctrl_ESPT's BSS138 does, and never drives
  the line HIGH: a pin driven HIGH would hold an open chain at run. The line is
  at 5 V, so a 3.3 V pin, such as a Raspberry Pi's, never connects to it directly.

**Not yet met.** What each board has on the line, from the board files in each
repo's `hardware/` (Ctrl_ESPT 2026-10-25, Loaf_x004 and the Slices on main
2026-12-24):

| Board | E-stop line |
| --- | --- |
| Loaf_x004 | `E_STOP_5V` passes bus pin 6 between the chain connectors (J2, J7) and the four Slice sockets, with no pull resistor |
| Ctrl_ESPT | `E_STOP_5V` has a 10 kOhm pull-up to +5V (R4), and a BSS138 level shifter (Q1) lets the ThingPlus pull it LOW |

Every Slice pulls the line down. With pin 6 open and the MCU's internal pull-up
off, the MCU pin reads LOW, which is stop, on all 40. No Slice inverts the line:
HIGH is run and LOW is stop at the MCU pin.

| Slices | From pin 6 to the MCU | Internal pull-up on the MCU pin |
| --- | --- | --- |
| Slice_FPSG, Slice_TEMP_NUCL_L4L, Slice_TEMP_NUCL_S4L (PA12), Slice_TEMP_PICO_L4L, Slice_TEMP_PICO_S2L (GPIO2) | 33 kOhm to the MCU pin, with 68 kOhm to ground there | lifts an open line above a valid LOW |
| Slice_SOLR | the same as the row after next, and a second 1 kOhm from the line to the gate of Q103 (the charger's enable), with another 100 kOhm to ground there | does not reach the line; D2 still reads LOW |
| Slice_SERV | the same as the next row, but 47 kOhm more in front of the buffer and a TLV803S that holds the buffer's input low while +5V is under 2.93 V; after +5V returns, the stop holds for another 0.12 to 0.28 s | does not reach the line; D2 still reads LOW |
| Slice_ACAR_L2L, Slice_ACAR_S2L, Slice_AOEM, Slice_AQDO, Slice_AQEC, Slice_AQOR, Slice_AQPH, Slice_BUCK, Slice_DCMT, Slice_GDHB, Slice_HEAT, Slice_IAQM, Slice_IOAC, Slice_IOCT, Slice_LEPD, Slice_LOAD, Slice_LVAI, Slice_PRTO_CONN_S2L, Slice_PRTO_SMT_S2L, Slice_PRTO_THTA_S2L, Slice_PRTO_THT_S2L, Slice_RLAY, Slice_RLHT, Slice_RTDM, Slice_STEP, Slice_TEMP_NANO_S2L, Slice_THMX, Slice_THRM_31855, Slice_THRM_31856, Slice_USBP, Slice_VCAC, Slice_VCDC | 1 kOhm to a 74LVC1G17 buffer, with 100 kOhm to ground at its input; the buffer drives D2 through 1 kOhm | does not reach the line; D2 still reads LOW |
| Slice_STPC | the same, with the buffer on +3V3 driving GPIO1 through 1 kOhm | does not reach the line; GPIO1 still reads LOW |

Behind a buffer, the internal pull-up of 20 to 50 kOhm works against 1 kOhm to a
driven LOW, and leaves D2 at 0.3 V or less. The five 3.3 V Slices have no buffer.
A pin driven HIGH there lifts an open line to about 2.5 V with two Slices on it,
and to 1.7 V with four (calculated), so another Slice may not see that stop.

Slice_SOLR loads the line twice, with two 100 kOhm. In a stack of sixteen Slices
that takes the run level from 4.32 to 4.28 V (calculated). Q103 hangs on the line
itself, not on the buffer: a stop switches the charger off also when the Slice has
no 5 V or no Nano.

On twelve Slices the buffer also gates the outputs in hardware: Slice_BUCK, Slice_DCMT,
Slice_GDHB, Slice_HEAT, Slice_IOAC, Slice_IOCT, Slice_RLAY, Slice_RLHT, Slice_SERV,
Slice_STEP, Slice_STPC and Slice_USBP. These have a BENCH solder jumper, open by default.
Closed, it adds a 10 kOhm pull-up to +5V on the line side of the buffer, which holds an
open line at run, so it is for the bench only.

So in a stack of these Slices on Loaf_x004 an open line reads stop, unless
something pulls the line up
([#20](https://github.com/feastorg/bread-infra/issues/20)): Ctrl_ESPT's
10 kOhm, a closed BENCH jumper, a 3.3 V Slice or an
[older board](#older-boards-without-a-buffer) whose firmware enables the internal
pull-up or drives the pin, or a G2 Slice_DCMT or Slice_RLHT (below).

`bread-slice-core` 0.2.0 reads the line without the pull-up
(`EStop::Input::NoPullUp`,
[feastorg/bread-slice-core#3](https://github.com/feastorg/bread-slice-core/issues/3)).
Slice_BUCK, Slice_LEPD, Slice_LVAI, Slice_RLAY, Slice_SERV, Slice_STEP,
Slice_THRM_31855, Slice_THRM_31856 and Slice_VCDC use it, and Slice_HEAT's own
code reads D2 with no pull-up; all ten take LOW as stop. Slice_DCMT and Slice_RLHT still use the default, which takes LOW as stop
and enables the pull-up. The bench test sketches of 21 more Slices read it without the pull-up too.
Slice_FPSG, Slice_STPC and the five templates have no firmware.

**By generation.** The rule is for G3: every G3 Slice carries the pull-down, and
its firmware reads the line without a pull-up (`EStop::Input::NoPullUp`). No G3
board has been ordered, so each is designed to the rule before it is.

G2 boards in service (Slice_DCMT, Slice_RLHT) have no pull-down. They keep the
firmware pull-up, which stops an open line floating, and they stop when the line
is pulled LOW, as their bench records test. A stack that mixes G2 and G3 Slices
has no open-line stop: the G2 pull-up holds an open chain at run. Such a stack
stops by pulling the line LOW, or by cutting the Loaf's power.

### Older boards without a buffer

Every Nano Slice has the buffer on main since 2026-12-24. A board made from older
files may not have one, whichever Slice it is: D2 is then on the bus line through
1 kOhm or directly.

**To tell,** take the Slice off the Loaf, with no USB, and with the BENCH jumper open,
if it has one. Measure from pin 6 of the bus socket to the Nano's D2. The Nano can
stay in:

- about 1 kOhm or less, down to 0 Ohm: no buffer;
- over 100 kOhm: there is a buffer, a 5-pin 74LVC1G17 between two 1 kOhm resistors.

On a board without a buffer:

- A sketch that drives D2 HIGH holds an open line at about 4.85 V with four Slices
  (calculated). **The whole stack stays at run.**
- The internal pull-up holds an open D2 at 3.3 to 4.2 V when no other Slice shares
  the line. That is above the ATmega328P's input-high threshold of 0.6 × 5 V = 3.0 V,
  so the Slice reads run. With four Slices the line sits at 1.7 to 2.8 V, between the
  thresholds of 1.5 V and 3.0 V, and the stop is not assured.
- A Slice that loses its 5 V pulls the line down
  ([One dead Slice stops the bus](stacking.md#one-dead-slice-stops-the-bus)).

## Boot

- Outputs are driven to their safe state before the main loop starts.
- The hardware watchdog (WDT) is enabled after the boot wait.

Through reset and the bootloader, before firmware runs, every pin is a
high-impedance input, except a Nano's D13, D0 and D1 (below). So every output
that can actuate a load has a defined safe level from reset without firmware:
an external resistor to the level that leaves the load off, or a load that is
off when its pin is high-impedance.

**D13, D0 and D1 on a Nano.** The Arduino boot loaders for the ATmega328P Nano
drive the pin of the on-board LED, D13, and use D0 and D1 as the serial port, so
D1 is an output
([ArduinoCore-avr](https://github.com/arduino/ArduinoCore-avr/tree/master/bootloaders)):

| Boot loader (Arduino IDE name) | Runs | D13 |
| --- | --- | --- |
| optiboot (ATmega328P) | after an external reset: the reset button, or a PC opening the USB serial port | an output with three HIGH pulses of about 60 ms, then LOW; an input again when the firmware starts |
| ATmegaBOOT (ATmega328P (Old Bootloader)) | after every reset, power-on included | an output with one HIGH pulse of 100 ms, then LOW; still an output when the firmware starts |

A pull resistor cannot hold a pin that is driven. So a load switched from D13
switches at such a reset, whatever resistor is fitted. Two rules follow for a board:

- **Nothing that heats or moves a load goes on D13 or D1.** No Slice on main breaks this:
  Slice_STEP's D13 is driver 1's direction, which moves nothing without a step.
- **Where another output drives D13, fit 430 Ohm in series.** Otherwise the two outputs fight
  until the boot loader is done. Slice_USBP (R50) and Slice_DCMT (R27) have it: at most 12 mA
  from 5 V.

Slice_RLHT meets the safe-level rule. On its current board 100 kOhm holds HTR_EN low,
which opens both relays and takes the supply from the triac's gate drive. On its older
boards each relay output drives an optocoupler LED (TCMT1100) through 180 Ohm, and an
undriven pin lights nothing. Slice_DCMT's
current board meets it too: 10 kOhm to +5V holds each BRAKE line high, and an inverter turns
that into a low INH on both half-bridges of the channel, which is off. Each PWM
line has 100 kOhm to ground. Its G2 boards do not: the PWM, DIRECTION and BRAKE
inputs of their LMD18200 drivers connect only to Nano pins
([feastorg/Slice_DCMT#66](https://github.com/feastorg/Slice_DCMT/issues/66)).

## A Slice That Heats, Moves or Switches a Load

Twelve Slices do: Slice_BUCK, Slice_DCMT, Slice_GDHB, Slice_HEAT, Slice_IOAC, Slice_IOCT,
Slice_RLAY, Slice_RLHT, Slice_SERV, Slice_STEP, Slice_STPC and Slice_USBP. Sensor Slices and
all others are exempt. An EZO-PMP pump on Slice_ACAR_S2L or Slice_ACAR_L2L is not covered: neither
a stop nor a timer switches it off. Each of the twelve, and every new Slice of this kind, meets two
rules:

- **A stop cuts the outputs in hardware,** without the sketch. All twelve boards on main do
  ([E-stop Polarity](#e-stop-polarity)). Boards made from older files may not. One stuck chip
  defeats it: [What a stop cannot do](stacking.md#what-a-stop-cannot-do).
- **The outputs go off by themselves 10 s after the controller's last command or keep-alive.** A
  controller that has crashed must not leave a heater on.

For the second rule:

- **The clock runs while something is on that the controller switched on over the bus.** It starts
  with the first such command that the Slice accepts. A target for a closed loop counts as on, also
  while the loop gives no output. Nothing has to arm it. Everything off, by the controller or by a
  stop, ends it: a silent bus is then no fault.
- **Only a command to this Slice or a keep-alive restarts it.** A command is one that can switch, move
  or heat something. One that the Slice refuses does not count. A setting, such as a gain, or clearing
  a trip is not one.
- **The keep-alive is `SET_WATCHDOG`, sent again.** It carries the time in ms, so send the time you want
  each time: 10000 for the default. While nothing is on it only stores the time, until the
  Slice restarts. A time over 60000 is refused and changes nothing.
- **Reading never restarts it:** no status query, no bare read, no bus scan. So a logger, or ten of
  them, cannot keep a heater on after the controller has died.
- **What a person types over USB is not timed.** It starts no clock, and it does not restart a running
  one.
- **When the clock runs out, every output of the Slice goes off,** also one that was typed on. The
  trip latches: the outputs stay off until it is cleared, and clearing starts nothing
  ([Command Watchdog](#command-watchdog)). The status LED is amber.
- **A heater that runs for days needs a controller that talks for days.** One keep-alive every 2.5 s is
  enough. A controller that only polls loses the output after 10 s, which is the safe side. A job
  without a controller is started over USB.
- **10 s is the default, and a controller may set another time** with `SET_WATCHDOG`, up to 60 s.
  Send the keep-alive at least four times in that time. 0 does not switch the timer off: it puts the
  10 s back. At the bench a typed command may still switch it off, as `WDOG=0` does on Slice_DCMT and
  Slice_RLHT.

Why 10 s: at 5 s, a rig that asks every 2.5 s lost its heater to one late message.

**"Off" is not harmless everywhere.** Where the sketch can switch the power, it is the state that an
e-stop gives the outputs, or the brake where the contracts name it, as for Slice_DCMT. On two boards
the sketch cannot:

- Slice_STEP: the timer stops the steps. **The motors stay powered and hold.** Only a stop frees them.
- Slice_SERV: the timer stops the pulses. **The servo supply stays on:** analog servos go limp, many
  digital ones hold. Only a stop cuts the supply.

On the others:

- Slice_STPC loses the holding torque: a raised load can fall. After a stop this goes for Slice_STEP
  and Slice_SERV too.
- Slice_DCMT and Slice_GDHB: a held load can drop.
- Slice_IOAC: the analog outputs go to 0 V. Slice_IOCT: the outputs open. Check what the connected
  device does then.
- Slice_RLAY: a load on an NC contact turns on.
- Slice_USBP: the device on the port loses its supply. A disk may be writing at that moment.
- Slice_RLHT: the heater is off, but its mains terminals stay live.

Plan the machine so that this state is safe.

**What it costs on the bus** (calculated). A keep-alive is 8 bytes: the address, type, opcode and
length, three bytes of data and the CRC, as in the lease form of `SET_WATCHDOG`. That is 74 clocks
with the start and the stop: about 0.75 ms at 100 kHz, and 1.5 ms at the 50 kHz that
[stacking](stacking.md#the-ic-bus) recommends.

| Each Slice gets a keep-alive | Eight Slices at 50 kHz | Keep-alives in a row that can be lost |
| --- | --- | --- |
| every 1 s | 1.2 % of the bus | 8 |
| every 2.5 s | 0.5 % | 2 |

Polls come on top, and keep nothing on. A status query, with its reply of 31 bytes, takes about 7 ms at
50 kHz: 5.5 % of the bus for eight Slices once a second.

**Not yet met.** Nothing changes on a board until its firmware does. Only Slice_DCMT and Slice_RLHT
have the timer, for their G1 and G2 boards, and it is off until a controller arms it. What restarts
it then depends on how it was armed:

- **With the lease form** and `BREAD_WATCHDOG_FLAG_COMMANDS_ONLY`: only commands that move or heat, and
  `SET_WATCHDOG`. That is what this rule asks, except that a refused command still counts. Send the
  flag with every keep-alive: the two-byte form, or a typed `WDOG=`, goes back to the next line.
- **Without the flag:** also every other valid message to the Slice, status queries, bare reads and
  lines typed over USB. A logger then keeps a heater on.

Either way it runs on through a stop and while everything is off. **Today `SET_WATCHDOG` with 0 switches
it off on these two, over the bus as well.** Never send 0 to them as a keep-alive.

Slice_HEAT takes targets over the bus and has no timer: when the controller dies it goes on heating.
The other nine take no command that switches a load over the bus today. They need the timer before
they do.

## Command Watchdog

The timer and trip latch behave the same in every Slice: a trip latches until
cleared, and clearing resumes nothing. What refreshes the watchdog is defined
in the contracts (`bread_watchdog.h`), which do not have
[the rule above](#a-slice-that-heats-moves-or-switches-a-load) yet. The trip action is per family.

**A timer that is always on takes away a sign of a reboot.** Today a controller that armed the timer
sees a reboot when `GET_WATCHDOG` says "disarmed"
([controller compatibility](https://github.com/feastorg/bread-crumbs-contracts/blob/main/docs/controller-compatibility.md)).
Without that, a controller needs another sign, so that it does not take a restarted Slice for one that
still runs its commands. It is part of the same change to the contracts.

## Serial Console

- Numeric arguments are parsed strictly. The whole token must parse, values
  must be finite and in range, and anything else is refused with no change.
- A serial command never bypasses a check that the CRUMBS path applies.
- Each main-loop pass handles at most one serial line. A line ends with LF or CR LF.
- A command takes exactly the numbers it uses. With more or fewer it is refused: two
  lines whose line end was lost, such as `1,1` and `1,15`, are then no command.
- **Nothing sent before a hold ended acts after it, except an `OFF` (next rule).** A
  hold is a stop, a latched fault or a watchdog trip. A command sent without its line end stays in the
  buffer through a hold, and the next line end then runs it: relays closed and
  motors turned that way in simulation. A line with a stale byte is refused, with an
  answer that says to send it again. Clearing the line in hand at the stop is not
  enough. Which bytes are stale, whether the firmware has read them or they still
  wait in the receive buffer:
  - **When a hold begins, every byte received before that moment.** No clear and no
    release makes such a byte good again.
    A further fault that latches while one is held counts as a hold that begins.
  - **When a hold ends, every byte received before that moment too,** with one
    exception: the lines behind a clear that was typed on the same serial link, such
    as `WDCLEAR`. The clear counts only if all of its bytes came after the hold began
    (below), so the lines behind it did too, and were sent to follow it. So a typed
    clear marks nothing as stale. It ends only its own hold: if another hold is on, or
    one begins or ends before such a line runs, that line is judged by that hold.
  - A release of the e-stop and a clear over I2C are no exception.
  - What counts is when a byte arrives. So a script must not send a clear as a routine:
    it would clear a hold that nobody has looked at, and the lines behind it would run.
- **An `OFF` always counts.** An `OFF` is a complete, valid command that can only take
  outputs to the state an e-stop gives them, such as `OFF`, `OFF 3` or `SET 2 OFF`.
  It is the one exception to the rule above: it is obeyed even when it is stale, and
  even when a newer command came over the other link, because refusing it leaves the
  outputs driven. It clears no stop, fault or latch, and starts nothing. A setpoint,
  speed, ramp, brake or direction is not an `OFF`, not even at zero: a Slice that has
  only those needs an `OFF` command.

  It counts at the end of any line, whatever stands before it: half a line that was
  cut, a line that is too long, or one with a zero byte. With anything but spaces
  behind it, it is no `OFF`. After a full receive buffer other input stays dropped,
  but an `OFF` at the end of a line still counts if anything but serial can turn an
  output on in that time, such as I2C. If only serial can, the outputs are already
  off, and the `OFF` may be dropped too.

  An `OFF` that covers one output must not hide another one on the same line behind a
  normal reply. When two are joined, as in `OFF 1OFF 2`, or have a damaged line end
  between them, turn off every output they name, or all of them.
- **A line that stops for 5 s before its end is dropped,** and the Slice says so. An
  `OFF` that waits like that is obeyed. Do both when the 5 s are over, not at the next
  byte. Take one `Serial.available()` for this check and read only that many bytes: a
  byte that arrives between two calls gets past it and completes the old line. If
  the rest of a dropped line can look like a command, as of `0,1,15` the `1,15`, refuse
  everything up to the next line end but an `OFF`.
- During a hold, a command that clears it, a setting or a query is taken only if
  all of its bytes came after the hold began. The clear itself is not stale.
- Once the receive buffer has been full, bytes are lost, and what is left can join
  up into a command that was never sent. The outputs, if the Slice has any, go to
  their safe state, and input, except such an `OFF`, is dropped until the line has
  been idle for 100 ms. If the buffer fills up again in that time, the outputs go to
  their safe state again.
- A stop, a fault or a clear leaves no target behind: outputs wait for a new
  command. With two command links, the command received last counts, whichever
  link it came over, except an `OFF`, which always counts.

Strict parsing and one line per pass are true in Slice_DCMT and Slice_RLHT
(Slice_DCMT#60 and #49, Slice_RLHT#51 and #39). The second rule is not yet:
some commands are still implemented separately for serial and CRUMBS
([feastorg/.github#3](https://github.com/feastorg/.github/issues/3)).

**Not yet met by every Slice.** Who follows the rules on holds, `OFF`, cut lines and a
full receive buffer, on main at 2026-12-27: Slice_BUCK, Slice_DCMT, Slice_HEAT, Slice_LEPD,
Slice_RLAY, Slice_RLHT, Slice_SERV and Slice_STEP, with one gap: Slice_LEPD, Slice_RLAY,
Slice_SERV and Slice_STEP take a setting or a query that was begun before a stop and
ends during it. It moves nothing.

- Slice_STEP: a stop is `OFF`, or a number other than 0 to 3, also with more numbers
  behind it: `9,1,15` stops. Only `OFF` counts behind other text, up to the next line end
  after a cut, or during a `3` move.
- Two `OFF`s on one line, also with a damaged line end between them, as in
  `OFF 1;OFF 2`: Slice_HEAT turns both heaters off, Slice_SERV stops all servos and
  Slice_RLAY opens each relay they name. On Slice_BUCK, Slice_DCMT, Slice_LEPD and
  Slice_STEP an `OFF` always means all.
- An `OFF` with a command behind it on the same line, such as `OFF 1;1,60,0`, is
  refused with an error, on Slice_BUCK and Slice_DCMT with the help text. Send it again.
- Slice_BUCK also takes CR alone as a line end. On the others no line ends with it.

**Slice_RLHT's** `OFF` turns both heaters off in either mode. `R1TEMP=0`, `R2TEMP=0`,
`R1TIME=0`, `R2TIME=0` and `MODE=CLOSED_LOOP` count in the same cases. The first four turn
off one heater, and only in their own mode. `MODE=CLOSED_LOOP` turns the heaters off only
from open loop. Two of the six on one line turn both heaters off, whatever stands between
them, as in `R1TEMP=0;R2TEMP=0` or `OFF;R2TEMP=0`. To turn both off, send `OFF`.

**Slice_DCMT's** `OFF` brakes both motors in every mode, as a press of the e-stop does. It takes
no motor number: `OFF 1` is no command. The brakes stay on until they are released.
`BRAKE1=1`, `M1PWM=0` and a setpoint of 0 are no `OFF`: they count only in a whole, new
line. A full receive buffer brakes both motors too, also those that a controller drives over
I2C. `OFF` is no hold: a controller can release the brakes and drive again. That is for its G1
and G2 boards, since [Slice_DCMT#189](https://github.com/feastorg/Slice_DCMT/pull/189). It has not
run on hardware.

Three sketches take serial lines but switch no output: Slice_LVAI, Slice_THRM_31855 and
Slice_VCDC. None of the three refuses a half-sent line or drops one that stops, and only
Slice_VCDC drops input after a full buffer.
