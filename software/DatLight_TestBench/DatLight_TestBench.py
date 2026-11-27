"""DatLight TestBench 1.1 — UAN. Uses the validated console protocol unchanged."""
import sys, csv, json, math, time, threading, statistics
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QFormLayout,QGroupBox,QLabel,QComboBox,QPushButton,QSpinBox,QDoubleSpinBox,QLineEdit,QProgressBar,QPlainTextEdit,QTabWidget,QTableWidget,QTableWidgetItem,QFileDialog,QMessageBox,QHeaderView)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from serial.tools import list_ports
import serial
import test_uart_simplex_echo as protocol

ROOT=Path(__file__).resolve().parent
MODES={'Simplex A → B':['AB'],'Simplex B → A':['BA'],'Simplex ambos sentidos':['AB','BA'],'Eco A → B → A':['ABA'],'Eco B → A → B':['BAB'],'Eco ambos iniciadores':['ABA','BAB'],'Caracterización completa':['AB','BA','ABA','BAB']}
LABELS={'AB':'Simplex A → B','BA':'Simplex B → A','ABA':'Eco A → B → A','BAB':'Eco B → A → B'}
SUMMARY_HEADERS=['Modalidad','Comparación','Bloques','TX (bytes)','RX (bytes)','Déficit RX','Bits','Errores bit','BER observada','Límite 95 %*','Tiempo medio (ms)','Mín. (ms)','Máx. (ms)','DE (ms)','Tasa efectiva (Mbps)']
DIRECT_HEADERS=['Enlace','Bloques','Bits comparados','Errores bit','BER observada','Límite 95 %*']
DIRECT={'receiver','responder'}
ERRORS=('PE','NE','FE','ORE','DMA','EVENTS','FAULT','MISMATCH','BIT_ERRORS')

def read_csv(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        required={'direction','repetition','size','role','port','ok',*protocol.FIELDS}
        if not required.issubset(reader.fieldnames or []): raise ValueError('CSV incompatible: faltan columnas del protocolo Echo/Simplex.')
        rows=[]
        for r in reader:
            if None in r or any(r.get(k) is None for k in required): raise ValueError('Fila CSV incompleta.')
            for k in ('repetition','size','ok',*protocol.FIELDS): r[k]=int(r[k])
            if r['direction'] not in LABELS or r['role'] not in ('initiator','responder','transmitter','receiver'): raise ValueError('Modalidad o rol desconocido.')
            if r['size']<=0 or not 0<=r['BIT_ERRORS']<=8*r['CHECKED'] or r['CHECKED']>r['size'] or r['ok'] not in (0,1): raise ValueError('Contadores inválidos.')
            rows.append(r)
    return rows

def groups(rows):
    g=defaultdict(list)
    for r in rows:g[(r['direction'],r['repetition'])].append(r)
    return g

def complete(mode, rr):
    roles={'initiator','responder'} if mode in ('ABA','BAB') else {'transmitter','receiver'}
    return len(rr)==2 and {r['role'] for r in rr}==roles and len({r['size'] for r in rr})==1 and len({r['port'] for r in rr})==2

def series(rows):
    # Separate one-way comparisons from round-trip comparisons; never pool them.
    out=defaultdict(list)
    for (mode,rep), rr in groups(rows).items():
        if not complete(mode,rr):continue
        for r in rr:
            if r['role'] in DIRECT or r['role']=='initiator':out[(mode,r['role'])].append(r)
    return out

def metrics(rr):
    # BER conditional on compared positions. A confidence bound is only shown
    # for fully received, fault-free, zero-error observations.
    bits=8*sum(r['CHECKED'] for r in rr); errors=sum(r['BIT_ERRORS'] for r in rr)
    valid=bool(rr) and all(r['CHECKED']==r['size']==r['RX'] and r['ok'] and not any(r[k] for k in protocol.ERRORS) for r in rr)
    bound=-math.expm1(math.log(.05)/bits) if bits and errors==0 and valid else None
    return bits,errors,errors/bits if bits else None,bound

def direct_series(rows):
    out={'A → B':[], 'B → A':[]}
    for (mode,role),rr in series(rows).items():
        if role in DIRECT:out['A → B' if mode in ('AB','ABA') else 'B → A'].extend(rr)
    return out

def metadata_text(path):
    if not path:return 'Condiciones experimentales: sin archivo'
    try:
        d=json.loads(Path(path).with_suffix('.json').read_text(encoding='utf-8'))
        return ' | '.join(f'{label}: {d.get(key) or "—"}' for key,label in [('enlace','Enlace'),('LiRe_A','LiRe A'),('LiRe_B','LiRe B'),('distancia_cm','Distancia (cm)'),('iluminacion_lux','Iluminación (lux)'),('observaciones','Observaciones')])
    except (OSError,ValueError,TypeError,AttributeError):return 'Condiciones experimentales: JSON asociado no disponible o inválido'

def fmt(x):return '—' if x is None else f'{x:.3e}'

class Worker(QThread):
    log=Signal(str); progress=Signal(int,int,float); rowset=Signal(object); outcome=Signal(str,str)
    def __init__(self, cfg, path, check=False):
        super().__init__(); self.cfg=cfg; self.path=path; self.check=check; self.cancel=threading.Event()
    def run(self):
        c=self.cfg; start=time.monotonic(); done=0; total=c['reps']*len(c['modes']); good=True
        try:
            with serial.Serial(c['a'],115200,timeout=3,write_timeout=3) as a, serial.Serial(c['b'],115200,timeout=3,write_timeout=3) as b:
                time.sleep(1)
                for p in (a,b):
                    p.reset_input_buffer(); ident=protocol.command(p,'ID'); self.log.emit(f'{p.port}: {ident}')
                    if ident!=protocol.IDENTITY:raise RuntimeError(f'{p.port}: firmware incompatible')
                if self.check:self.outcome.emit('Identificación correcta','');return
                with open(self.path,'w',encoding='utf-8',newline='') as f:
                    writer=csv.DictWriter(f,fieldnames=['direction','repetition','size','role','port','ok','comparison_ber',*protocol.FIELDS]); writer.writeheader();f.flush()
                    try:
                        for rep in range(1,c['reps']+1):
                            for mode in c['modes']:
                                if self.cancel.is_set():break
                                rows=protocol.run(a,b,mode,c['size'],rep)
                                writer.writerows(rows);f.flush();done+=1
                                ok=all(r['ok'] for r in rows);good &= ok
                                self.rowset.emit(rows);self.progress.emit(done,total,time.monotonic()-start)
                                self.log.emit(f'{LABELS[mode]} #{rep}: '+('OK' if ok else 'ERROR'))
                            if self.cancel.is_set():break
                    finally:
                        for p in (a,b):
                            try:protocol.command(p,'STOP')
                            except Exception:pass
            self.outcome.emit('Cancelada; CSV parcial conservado' if self.cancel.is_set() else ('Prueba satisfactoria' if good else 'Prueba con errores'),str(self.path))
        except Exception as e:self.outcome.emit('Error: '+str(e),str(self.path) if self.path and self.path.exists() else '')

class Window(QMainWindow):
    def __init__(self):
        super().__init__();self.setWindowTitle('DatLight TestBench V1.1 | Universidad Antonio Nariño');self.resize(1200,820);self.rows=[];self.worker=None;self.path=None
        root=QWidget();self.setCentralWidget(root);layout=QVBoxLayout(root)
        title=QLabel('<h2>DatLight TestBench V1.1</h2>Universidad Antonio Nariño · Sede Villavicencio<br>Caracterización de enlaces simplex y eco alternado')
        layout.addWidget(title)
        self.tabs=QTabWidget();layout.addWidget(self.tabs,1)
        control=QWidget();self.tabs.addTab(control,'Pruebas');cl=QVBoxLayout(control)
        config=QHBoxLayout();cl.addLayout(config)
        ports=QGroupBox('Conexión USB CDC');pf=QFormLayout(ports);self.a=QComboBox();self.b=QComboBox();self.a.setEditable(True);self.b.setEditable(True);pf.addRow('Estación A',self.a);pf.addRow('Estación B',self.b);refresh=QPushButton('Actualizar puertos');refresh.clicked.connect(self.refresh);pf.addRow(refresh);self.check=QPushButton('Verificar conexión');self.check.clicked.connect(lambda:self.start(True));pf.addRow(self.check);pf.addRow(QLabel('UART: 2 Mbps · 8N1 (fijo en firmware)'));config.addWidget(ports)
        test=QGroupBox('Configuración de prueba');tf=QFormLayout(test);self.mode=QComboBox();self.mode.addItems(MODES);self.mode.setCurrentText('Caracterización completa');self.profile=QComboBox();self.profile.addItems(['Básica','Extendida']);self.size=QSpinBox();self.size.setRange(1,4096);self.size.setValue(4096);self.reps=QSpinBox();self.reps.setRange(1,1000000);self.extended_reps=1000;self.reps.setValue(1);self.reps.setEnabled(False);self.profile.currentTextChanged.connect(self.profile_changed);tf.addRow('Modalidad',self.mode);tf.addRow('Perfil',self.profile);tf.addRow('Bytes por bloque',self.size);tf.addRow('Repeticiones por modalidad',self.reps);config.addWidget(test)
        env=QGroupBox('Condiciones experimentales');ef=QFormLayout(env);self.link=QComboBox();self.link.addItems(['Eléctrico','Óptico']);self.ra=QComboBox();self.rb=QComboBox()
        for r in (self.ra,self.rb):r.addItems(['No aplica','PIN','S12','S13','Otro'])
        self.dist=QLineEdit();self.lux=QLineEdit();self.notes=QLineEdit();ef.addRow('Enlace',self.link);ef.addRow('LiRe A',self.ra);ef.addRow('LiRe B',self.rb);ef.addRow('Distancia (cm)',self.dist);ef.addRow('Iluminación (lux)',self.lux);ef.addRow('Observaciones',self.notes);config.addWidget(env)
        actions=QHBoxLayout();self.go=QPushButton('Iniciar prueba');self.go.clicked.connect(lambda:self.start(False));self.stop=QPushButton('Cancelar después del bloque');self.stop.setEnabled(False);self.stop.clicked.connect(self.cancel);actions.addWidget(self.go);actions.addWidget(self.stop);cl.addLayout(actions);self.bar=QProgressBar();cl.addWidget(self.bar);self.status=QLabel('Listo');cl.addWidget(self.status);self.log=QPlainTextEdit();self.log.setReadOnly(True);self.log.setMaximumBlockCount(0);cl.addWidget(self.log,1)
        analysis=QWidget();self.tabs.addTab(analysis,'Análisis CSV');al=QVBoxLayout(analysis);ar=QHBoxLayout();load=QPushButton('Importar CSV');load.clicked.connect(self.load);ar.addWidget(load);self.export=QPushButton('Exportar resumen CSV');self.export.clicked.connect(self.save_summary);ar.addWidget(self.export);self.filename=QLabel('Sin archivo');ar.addWidget(self.filename,1);al.addLayout(ar);self.summary=QLabel('Sin resultados');self.summary.setWordWrap(True);al.addWidget(self.summary);self.conditions=QLabel();self.conditions.setWordWrap(True);al.addWidget(self.conditions);self.table=QTableWidget(0,len(SUMMARY_HEADERS));self.table.setHorizontalHeaderLabels(SUMMARY_HEADERS);self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents);self.table.horizontalHeader().setStretchLastSection(True);self.table.setEditTriggers(QTableWidget.NoEditTriggers);al.addWidget(self.table,2);al.addWidget(QLabel('BER directa consolidada por enlace (simplex + ida del eco)'));self.direct_table=QTableWidget(0,6);self.direct_table.setHorizontalHeaderLabels(DIRECT_HEADERS);self.direct_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch);self.direct_table.setEditTriggers(QTableWidget.NoEditTriggers);al.addWidget(self.direct_table,1);al.addWidget(QLabel('* Cero errores, bloques íntegros y sin fallos; modelo de errores independientes y probabilidad constante. Eco en origen = ida y vuelta.'))
        graphs=QWidget();self.tabs.addTab(graphs,'Gráficas');gl=QVBoxLayout(graphs);gr=QHBoxLayout();self.graph=QComboBox();self.graph.addItems(['Tiempos por intercambio','Histograma RTT','Errores por modalidad','BER y límite superior','Tasa útil TX','Pruebas satisfactorias','Tiempo medio y desviación','BER acumulada directa','Pérdida de datos']);self.graph.currentTextChanged.connect(self.plot);gr.addWidget(self.graph);save=QPushButton('Guardar gráfica PNG');save.clicked.connect(self.save_plot);gr.addWidget(save);gl.addLayout(gr);self.fig=Figure(figsize=(9,5),layout='constrained');self.canvas=FigureCanvasQTAgg(self.fig);gl.addWidget(self.canvas,1);self.refresh();self.plot()
    def profile_changed(self, text):
        if text=='Extendida':
            self.reps.setValue(self.extended_reps);self.reps.setEnabled(True)
        else:
            self.extended_reps=self.reps.value();self.reps.setValue(1);self.reps.setEnabled(False)
    def refresh(self):
        ports=[p.device for p in list_ports.comports()];a=self.a.currentText() or 'COM4';b=self.b.currentText() or 'COM5'
        for box,v in ((self.a,a),(self.b,b)):box.clear();box.addItems(ports);box.setCurrentText(v)
    def start(self,check):
        if self.worker and self.worker.isRunning():return
        a=self.a.currentText().strip();b=self.b.currentText().strip()
        if not a or not b or a.upper()==b.upper():QMessageBox.warning(self,'Puertos','Seleccione dos puertos distintos.');return
        c=dict(a=a,b=b,size=self.size.value(),reps=1 if self.profile.currentText()=='Básica' else self.reps.value(),modes=MODES[self.mode.currentText()],enlace=self.link.currentText(),LiRe_A=self.ra.currentText(),LiRe_B=self.rb.currentText(),distancia_cm=self.dist.text(),iluminacion_lux=self.lux.text(),observaciones=self.notes.text(),firmware=protocol.IDENTITY)
        path=None
        if not check:
            default=ROOT/('uart_simplex_echo_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.csv');p,_=QFileDialog.getSaveFileName(self,'Guardar resultados',str(default),'CSV (*.csv)')
            if not p:return
            path=Path(p);path=path if path.suffix.lower()=='.csv' else path.with_suffix('.csv')
            try:path.with_suffix('.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')
            except OSError as e:QMessageBox.warning(self,'Archivo',str(e));return
            self.rows=[];self.path=path;self.log.clear();self.bar.setValue(0);self.update_analysis()
        self.go.setEnabled(False);self.check.setEnabled(False);self.stop.setEnabled(not check);self.status.setText('Conectando...');self.worker=Worker(c,path,check);self.worker.log.connect(self.log.appendPlainText);self.worker.rowset.connect(self.add_rows);self.worker.progress.connect(self.on_progress);self.worker.outcome.connect(self.done);self.worker.finished.connect(self.release);self.worker.start()
    def cancel(self):
        if self.worker:self.worker.cancel.set();self.stop.setEnabled(False);self.status.setText('Cancelando al terminar el bloque actual...')
    def add_rows(self,rows):self.rows.extend(rows)
    def on_progress(self,n,total,seconds):
        self.bar.setMaximum(total);self.bar.setValue(n);self.status.setText(f'{n}/{total} · {seconds:.1f} s · restante estimado {seconds*(total-n)/max(n,1):.1f} s')
    def done(self,msg,path):
        self.status.setText(msg);self.log.appendPlainText(msg+ ('\nCSV: '+path if path else ''))
        if path:self.path=Path(path);self.update_analysis();self.plot()
    def release(self):self.go.setEnabled(True);self.check.setEnabled(True);self.stop.setEnabled(False)
    def load(self):
        if self.worker and self.worker.isRunning():QMessageBox.warning(self,'Prueba activa','Finalice la prueba antes de importar.');return
        p,_=QFileDialog.getOpenFileName(self,'Importar resultados','','CSV (*.csv)')
        if not p:return
        try:rows=read_csv(p)
        except Exception as e:QMessageBox.warning(self,'CSV',str(e));return
        self.rows=rows;self.path=Path(p);self.update_analysis();self.plot()
    def summary_rows(self):
        out=[]
        for (mode,role),rr in sorted(series(self.rows).items(),key=lambda item:(list(LABELS).index(item[0][0]),item[0][1]=='initiator')):
            bits,err,ber,bound=metrics(rr)
            times=[r['TEST_MS'] for r in rr]; mean=statistics.mean(times)
            # Effective verified receive rate, not physical baud or TX-only rate.
            rate=8*sum(r['RX'] for r in rr)/sum(times)/1000 if sum(times) else None
            out.append([LABELS[mode],'Ida y retorno' if role=='initiator' else 'Directa (ida)',len(rr),sum(r['TX'] for r in rr),sum(r['RX'] for r in rr),sum(max(0,r['size']-r['RX']) for r in rr),bits,err,fmt(ber),fmt(bound),f'{mean:.2f}',min(times),max(times),f'{statistics.stdev(times):.3f}' if len(times)>1 else '—',f'{rate:.3f}' if rate is not None else '—'])
        return out
    def direct_rows(self):
        return [[label,len(rr),*metrics(rr)[:2],fmt(metrics(rr)[2]),fmt(metrics(rr)[3])] for label,rr in direct_series(self.rows).items() if rr]
    def update_analysis(self):
        g=groups(self.rows);valid=[rr for (m,_),rr in g.items() if complete(m,rr)];ok=sum(all(r['ok'] for r in rr) for rr in valid);self.filename.setText(self.path.name if self.path else 'Sin archivo')
        self.summary.setText(f'Intercambios completos: {len(valid)} | OK: {ok} | Fallidos: {len(valid)-ok} | Grupos incompletos excluidos: {len(g)-len(valid)} | Bits comparados (incluye eco): {8*sum(r["CHECKED"] for rr in valid for r in rr):,} | TX: {sum(r["TX"] for rr in valid for r in rr):,} bytes | RX: {sum(r["RX"] for rr in valid for r in rr):,} bytes')
        self.conditions.setText(metadata_text(self.path))
        for table,data in ((self.table,self.summary_rows()),(self.direct_table,self.direct_rows())):
            table.setRowCount(len(data))
            for i,row in enumerate(data):
                for j,v in enumerate(row):table.setItem(i,j,QTableWidgetItem(str(v)))
    def save_summary(self):
        p,_=QFileDialog.getSaveFileName(self,'Exportar resumen','resumen_datlight.csv','CSV (*.csv)')
        if p:
            try:
                with open(p,'w',encoding='utf-8-sig',newline='') as f:
                    w=csv.writer(f);w.writerow(SUMMARY_HEADERS);w.writerows(self.summary_rows())
                with open(Path(p).with_name(Path(p).stem+'_ber_directa.csv'),'w',encoding='utf-8-sig',newline='') as f:
                    w=csv.writer(f);w.writerow(DIRECT_HEADERS);w.writerows(self.direct_rows())
            except OSError as e:QMessageBox.warning(self,'Exportación',str(e))
    def plot(self,*_):
        self.fig.clear();ax=self.fig.add_subplot(111);kind=self.graph.currentText();g=groups(self.rows);valid=[(m,rr) for (m,_),rr in g.items() if complete(m,rr)];by=defaultdict(list)
        for m,rr in valid:by[m].append(next(r for r in rr if r['role'] in ('initiator','transmitter')))
        if not valid:ax.text(.5,.5,'Importe un CSV o ejecute una prueba',ha='center',va='center',transform=ax.transAxes);self.canvas.draw();return
        by={m:sorted(by[m],key=lambda r:r['repetition']) for m in LABELS if m in by}
        basic=all(len(rr)==1 for rr in by.values())
        if kind=='Tiempos por intercambio':
            if basic:
                ax.bar(list(by),[rr[0]['TEST_MS'] for rr in by.values()]);ax.set_ylabel('Tiempo total (ms)')
            else:
                for m,rr in by.items():ax.plot([r['repetition'] for r in rr],[r['TEST_MS'] for r in rr],label=m,marker='.',linewidth=.8)
                ax.set(xlabel='Repetición',ylabel='Tiempo total (ms)');ax.legend()
        elif kind=='Tiempo medio y desviación':
            ax.bar(list(by),[statistics.mean(r['TEST_MS'] for r in rr) for rr in by.values()],yerr=[statistics.stdev(r['TEST_MS'] for r in rr) if len(rr)>1 else 0 for rr in by.values()],capsize=4);ax.set_ylabel('Tiempo medio (ms); DE muestral si n > 1')
        elif kind=='Pérdida de datos':
            ax.bar(list(by),[sum(max(0,r['size']-r['RX']) for m,rr in valid if m==k for r in rr if r['role']!='transmitter') for k in by]);ax.set_ylabel('Déficit de bytes recibidos respecto al objetivo')
        elif kind=='BER acumulada directa':
            for label,rr in direct_series(self.rows).items():
                if not rr:continue
                rr=sorted(rr,key=lambda r:(r['repetition'],list(LABELS).index(r['direction'])))
                bits=errors=0;good=True;xs=[];ys=[];bs=[]
                for r in rr:
                    bits+=8*r['CHECKED'];errors+=r['BIT_ERRORS'];good &= bool(r['ok'] and r['CHECKED']==r['size']==r['RX'] and not any(r[k] for k in protocol.ERRORS))
                    xs.append(bits);ys.append(errors/bits if bits else math.nan);bs.append(-math.expm1(math.log(.05)/bits) if bits and not errors and good else math.nan)
                ax.plot(xs,ys,label=label+' BER',marker='.');ax.plot(xs,bs,'--',label=label+' límite 95 %')
            ax.set(xlabel='Bits comparados directamente',ylabel='BER (escala lineal)');ax.legend()
        elif kind=='Histograma RTT':
            for m in ('ABA','BAB'):
                if m in by:ax.hist([r['TEST_MS'] for r in by[m]],bins='auto',alpha=.55,label=m)
            ax.set(xlabel='RTT (ms)',ylabel='Frecuencia');
            if any(m in by for m in ('ABA','BAB')):ax.legend()
            else:ax.text(.5,.5,'Sin ecos',transform=ax.transAxes,ha='center')
        elif kind=='Errores por modalidad':
            keys=list(by);bottom=[0]*len(keys)
            for e in ('NE','FE','ORE','PE','DMA','FAULT','BIT_ERRORS'):
                v=[sum(r[e]!=0 for m,rr in valid if m==k for r in rr) for k in keys];ax.bar(keys,v,bottom=bottom,label=e);bottom=[a+b for a,b in zip(bottom,v)]
            ax.set_ylabel('Registros de nodo con indicador distinto de cero');ax.legend()
        elif kind=='BER y límite superior':
            labels=[];vals=[];bounds=[]
            for (m,role),rr in sorted(series(self.rows).items()):
                _,_,ber,bound=metrics(rr);labels.append(m+' '+('RTT' if role=='initiator' else 'ida'));vals.append(ber if ber is not None else math.nan);bounds.append(bound if bound is not None else math.nan)
            x=list(range(len(labels)));ax.bar([i-.18 for i in x],vals,.36,label='BER observada');ax.bar([i+.18 for i in x],bounds,.36,label='Límite 95 % (si aplicable)');ax.set_xticks(x,labels,rotation=25);ax.set_ylabel('BER (escala lineal)');ax.legend()
        elif kind=='Tasa útil TX':
            for m,rr in by.items():
                r=[x for x in rr if x['TX_MS']>0 and x['TX']==x['size']]
                if basic and r:ax.bar(m,8*r[0]['TX']/r[0]['TX_MS']/1000)
                elif not basic:ax.plot([x['repetition'] for x in r],[8*x['TX']/x['TX_MS']/1000 for x in r],'.-',label=m)
            ax.axhline(1.6,ls='--',label='Máximo 8N1');ax.set(xlabel='Repetición',ylabel='Mbit/s (resolución 1 ms)');ax.legend()
        else:
            keys=list(by);ok=[sum(all(r['ok'] for r in rr) for m,rr in valid if m==k) for k in keys];bad=[len(by[k])-o for k,o in zip(keys,ok)];ax.bar(keys,ok,label='OK');ax.bar(keys,bad,bottom=ok,label='Error');ax.legend();ax.set_ylabel('Intercambios')
        ax.set_title(kind+'\n'+metadata_text(self.path).split(' | Observaciones:')[0],fontsize=11);ax.grid(axis='y',alpha=.2);self.canvas.draw()
    def save_plot(self):
        p,_=QFileDialog.getSaveFileName(self,'Guardar gráfica','datlight.png','PNG (*.png)')
        if p:self.fig.savefig(p,dpi=300)
    def closeEvent(self,event):
        if self.worker and self.worker.isRunning():self.cancel();event.ignore();QMessageBox.information(self,'Prueba activa','Espere la finalización del bloque actual y cierre nuevamente.')
        else:event.accept()

if __name__=='__main__':
    app=QApplication(sys.argv);app.setStyle('Fusion');app.setStyleSheet('QGroupBox{font-weight:bold;margin-top:12px;padding-top:12px;} QPushButton{padding:7px 12px;} QTabBar::tab:selected{background:#123251;color:white;} QTabBar::tab{padding:9px 16px;}');w=Window();w.show();sys.exit(app.exec())
