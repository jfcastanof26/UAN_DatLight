import argparse
import csv
import time
from datetime import datetime
from pathlib import Path
import serial

IDENTITY = 'DATLIGHT UART V1.1 2000000 8N1'
ERRORS = ('MISMATCH','BIT_ERRORS','PE','NE','FE','ORE','DMA','EVENTS','LAST_ERROR','FAULT')
FIELDS = ('TX','RX','TARGET','CHECKED','MISMATCH','BIT_ERRORS','PE','NE','FE','ORE','DMA','EVENTS','LAST_ERROR','FAULT','TX_MS','TEST_MS')


def command(port, text):
    port.write((text + '\n').encode('ascii'))
    port.flush()
    line = port.readline().decode('ascii', errors='replace').strip()
    if not line.startswith('OK '):
        raise RuntimeError(f'{port.port}: {text}: {line or "sin respuesta"}')
    return line[3:]


def run(a, b, mode, n, repetition):
    source, dest = (a,b) if mode in ('AB','ABA') else (b,a)
    echo = mode in ('ABA','BAB')
    seed = 17 if source is a else 91
    command(dest, f'ARM {n} {seed} {1 if echo else 3}')
    command(source, f'ARM {n} {seed} {0 if echo else 2}')
    command(source, 'START')
    # Avoid USB requests during a normal 4096-byte echo (~47 ms).
    deadline = time.monotonic() + 11.0
    time.sleep(0.100)
    pending = [source, dest]
    while pending and time.monotonic() < deadline:
        pending = [p for p in pending if command(p, 'STATUS') != 'STATE 3']
        if pending:
            time.sleep(0.050)
    for p in pending:
        command(p, 'STOP')
    rows = []
    for p, role, tx, rx in ((source, 'initiator' if echo else 'transmitter', n, n if echo else 0),
                            (dest, 'responder' if echo else 'receiver', n if echo else 0, n)):
        if command(p, 'STATUS') != 'STATE 3':
            raise RuntimeError(f'{p.port}: prueba no finalizada')
        data = {k: int(v) for k,v in (item.split('=') for item in command(p,'RESULTS').split())}
        ok = (data['TARGET'] == n and data['TX'] == tx and data['RX'] == rx
              and data['CHECKED'] == rx and not any(data[k] for k in ERRORS))
        ber = data['BIT_ERRORS'] / (8*rx) if rx and data['CHECKED'] == rx and data['RX'] == rx else ''
        rows.append(dict(direction=mode,repetition=repetition,size=n,role=role,port=p.port,ok=int(ok),comparison_ber=ber,**{k:data[k] for k in FIELDS}))
        print(f'{mode} #{repetition} {p.port} {role}: TX={data["TX"]} RX={data["RX"]} CHECKED={data["CHECKED"]} BIT_ERRORS={data["BIT_ERRORS"]} FAULT={data["FAULT"]} TEST_MS={data["TEST_MS"]} | {"OK" if ok else "ERROR"}',flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('a',nargs='?',default='COM4')
    parser.add_argument('b',nargs='?',default='COM5')
    parser.add_argument('--size',type=int,default=4096)
    parser.add_argument('--repetitions',type=int,default=1)
    parser.add_argument('--modes',nargs='+',choices=['AB','BA','ABA','BAB'],default=['AB','BA','ABA','BAB'])
    args = parser.parse_args()
    if args.a.upper()==args.b.upper() or not 1<=args.size<=4096 or args.repetitions<1:
        parser.error('Puertos distintos, bloque 1..4096 y repeticiones positivas requeridos')
    path = Path(__file__).resolve().parent / ('uart_simplex_echo_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.csv')
    success=True
    with serial.Serial(args.a,115200,timeout=3,write_timeout=3) as a, serial.Serial(args.b,115200,timeout=3,write_timeout=3) as b:
        time.sleep(1)
        for p in (a,b):
            p.reset_input_buffer()
            identity=command(p,'ID')
            print(p.port,identity)
            if identity != IDENTITY:
                raise RuntimeError(f'{p.port}: firmware incompatible: {identity}')
        with path.open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=['direction','repetition','size','role','port','ok','comparison_ber',*FIELDS])
            writer.writeheader(); f.flush()
            try:
                for i in range(1,args.repetitions+1):
                    for mode in args.modes:
                        rows=run(a,b,mode,args.size,i)
                        writer.writerows(rows); f.flush()
                        success &= all(row['ok'] for row in rows)
            finally:
                for p in (a,b):
                    try: command(p,'STOP')
                    except (RuntimeError,serial.SerialException): pass
                print('CSV:',path,flush=True)
    print('RESULTADO GLOBAL:', 'OK' if success else 'ERROR')
    return 0 if success else 1

if __name__=='__main__':
    raise SystemExit(main())
