# IDEC PLC Emulator

This is a Linux pseudo-terminal emulator for the IDEC MicroSmart Maintenance
Protocol used by `MiSmSerial` and IDEC-TUI. IDEC-TUI talks to it through its
normal serial configuration, so the real framing, BCC, parsing, and command
paths are exercised without a PLC.


```bash
cd idec_plc_emulator
python3 idec_emu.py 
```

The first line printed is the serial path. Configure IDEC-TUI
to use that device:

```text
/dev/pts/3
```


Keep the emulator running in that terminal, then start IDEC-TUI in another
terminal. Use its `config` command and select `/dev/pts/3`, 9600 baud,
device `FF`, and either BCC mode `auto` or `enq`.

Without `--link`, the emulator prints an allocated path such as `/dev/pts/7`.
That path exists only while the emulator is running.


## Configuration

Edit `plc.json` to define initial word and bit values. JSON numeric values may
be decimal numbers or strings such as `"0x026E"`.

```json
{
  "device": "FF",
  "reply_delay": 0,
  "drop_every": 0,
  "registers": {
    "D100": 250,
    "M8000": 1,
    "X0": 0,
    "Y0": 0
  }
}
```

- `reply_delay` delays each response by the specified number of seconds.
- `drop_every: 5` drops every fifth response to test timeout handling.
- Lowercase `t` represents timer current values; uppercase `T` represents
  timer preset values.

Writes made during a session update memory but are not written back to JSON.
Restarting the emulator restores the configured state.

## Implemented protocol operations

- Single and block word reads/writes
- Bit reads/writes for X, Y, M, and R
- Float and unsigned-integer helpers through block operations
- Timer information reads and timer/counter writes
- Error-register reads
- Force enable, forced value, and force mask frames
- BCC validation with both ENQ and no-ENQ request modes
- Device `FF` broadcast and configured device addressing
- Configurable response delays and dropped responses

## Tests

```bash
python3 -m unittest -v test_emulator.py
```

For frame logging:

```bash
python3 idec_emu.py --config plc.json --link /tmp/idec-plc --verbose
```
