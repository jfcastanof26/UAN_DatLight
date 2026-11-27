import argparse
import csv
import time
from datetime import datetime
from pathlib import Path
import serial


def command(port, text):
    port.write((text + '\n').encode('ascii'))
    port.flush()
    line = port.readline().decode('ascii', errors='replace').strip()
    if not line.startswith('OK '):
        raise RuntimeError(f'{port.port}: {text}: {line or "sin respuesta"}')
    return line[3:]


def run(a, b, direction, n, repetition):
    initiator, responder = (a, b) if direction == 'ABA' else (b, a)
    seed = 17 if direction == 'ABA' else 91
    command(responder, f'ARM {n} {seed} 1')
    command(initiator, f'ARM {n} {seed} 0')
    command(initiator, 'START')
    # No CDC application traffic during normal transfer or firmware timeout.
    time.sleep(3)
    rows = []
    for role, port in [('initiator', initiator), ('responder', responder)]:
        if command(port, 'STATUS') != 'STATE 3':
            command(port, 'STOP')
        data = {k: int(v) for k, v in (p.split('=') for p in command(port, 'RESULTS').split())}
        ok = (data['TX'] == data['RX'] == data['TARGET'] == data['CHECKED'] == n
              and not any(data[k] for k in ('MISMATCH','BIT_ERRORS','PE','NE','FE','ORE','DMA','EVENTS','FAULT')))
        # At origin this measures round-trip comparison, not return-only BER.
        ber = data['BIT_ERRORS'] / (8 * data['CHECKED']) if data['CHECKED'] == n else ''
        row = dict(direction=direction, repetition=repetition, size=n, role=role, port=port.port,
                   ok=int(ok), comparison_ber=ber, **data)
        rows.append(row)
        print(f'{direction} {role} {port.port}: {data} | {"OK" if ok else "ERROR"}', flush=True)
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument('a', nargs='?', default='COM4')
    p.add_argument('b', nargs='?', default='COM5')
    p.add_argument('--size', type=int, default=4096)
    p.add_argument('--repetitions', type=int, default=1)
    args = p.parse_args()
    if args.a.upper() == args.b.upper() or not 1 <= args.size <= 4096 or args.repetitions < 1:
        p.error('Puertos distintos, bloque 1..4096 y repeticiones positivas requeridos')
    path = Path(__file__).resolve().parent / ('uart_echo_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.csv')
    success = True
    with serial.Serial(args.a, 115200, timeout=3, write_timeout=3) as a, serial.Serial(args.b, 115200, timeout=3, write_timeout=3) as b:
        time.sleep(1)
        for port in (a, b):
            port.reset_input_buffer()
            identity = command(port, 'ID')
            print(port.port, identity)
            if identity != 'DATLIGHT UART ECHO V1 2000000 8N1':
                raise RuntimeError(f'{port.port}: firmware de eco incorrecto')
        with path.open('w', newline='', encoding='utf-8') as f:
            writer = None
            try:
                for repetition in range(1, args.repetitions + 1):
                    for direction in ('ABA', 'BAB'):
                        for row in run(a, b, direction, args.size, repetition):
                            if writer is None:
                                writer = csv.DictWriter(f, fieldnames=list(row)); writer.writeheader()
                            writer.writerow(row); f.flush(); success &= bool(row['ok'])
            finally:
                for port in (a, b):
                    try: command(port, 'STOP')
                    except (RuntimeError, serial.SerialException): pass
                print('CSV:', path)
    print('RESULTADO GLOBAL:', 'OK' if success else 'ERROR')
    return 0 if success else 1


if __name__ == '__main__':
    raise SystemExit(main())
