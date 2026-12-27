package defpackage;

import android.media.ImageWriter;
import android.os.Handler;
import android.os.Trace;
import android.util.Log;
import android.view.Surface;
import java.util.Map;
import java.util.Objects;

/* JADX INFO: compiled from: PG */
/* JADX INFO: loaded from: classes.dex */
public final class tk implements qi {
    private static final long f;
    public final uj a;
    public final boolean b;
    public boolean d;
    public tj e;
    private final Map h;
    private final Map i;
    private final rw j;
    private final zm l;
    private final dcz m;
    private final int g = 1;
    private final int k = tl.a.c();
    public final Object c = new Object();

    static {
        long j = aeat.a;
        f = adyi.y(2, aeav.SECONDS);
    }

    public tk(uj ujVar, dcz dczVar, int i, Map map, Map map2, rw rwVar, boolean z) {
        this.a = ujVar;
        this.m = dczVar;
        this.h = map;
        this.i = map2;
        this.j = rwVar;
        this.b = z;
        zm zmVar = null;
        if (!((yg) rwVar).k.isEmpty()) {
            yc ycVar = (yc) aarh.aI(((yg) rwVar).k);
            Surface surfaceA = ujVar.a();
            if (surfaceA == null) {
                throw new IllegalStateException("inputSurface is required to create instance of imageWriter.");
            }
            try {
                int i2 = zm.b;
                int i3 = ycVar.a;
                rv rvVar = new rv(ycVar.b);
                Handler handlerJ = dczVar.j();
                handlerJ.getClass();
                ImageWriter imageWriterNewInstance = ImageWriter.newInstance(surfaceA, 20, rvVar.a);
                imageWriterNewInstance.getClass();
                zm zmVar2 = new zm(imageWriterNewInstance, i3);
                imageWriterNewInstance.setOnImageReleasedListener(zmVar2, handlerJ);
                zmVar = zmVar2;
            } catch (RuntimeException e) {
                Log.e("CXCP", "Failed to create ImageWriter for session " + this.a + "! Reprocessing will not be supported!", e);
            }
            if (zmVar != null) {
                uj ujVar2 = this.a;
                Objects.toString(zmVar);
                Objects.toString(ujVar2);
            }
        }
        this.l = zmVar;
    }

    /* JADX WARN: Bottom block not found for handler: all -> 0x02e7 */
    /* JADX WARN: Code duplicated, block: B:161:0x03c1 A[DONT_INVERT] */
    /* JADX WARN: Code duplicated, block: B:162:0x03c3  */
    /* JADX WARN: Code duplicated, block: B:164:0x03ca  */
    /* JADX WARN: Code duplicated, block: B:165:0x03ce  */
    /* JADX WARN: Code duplicated, block: B:169:0x03d3  */
    /* JADX WARN: Code duplicated, block: B:171:0x03df  */
    /* JADX WARN: Code duplicated, block: B:174:0x03f0  */
    /* JADX WARN: Code duplicated, block: B:176:0x03fc  */
    /* JADX WARN: Code duplicated, block: B:179:0x0405 A[DONT_INVERT] */
    /* JADX WARN: Code duplicated, block: B:180:0x0407  */
    /* JADX WARN: Code duplicated, block: B:183:0x0414  */
    /* JADX WARN: Code duplicated, block: B:190:0x0441 A[DONT_GENERATE] */
    /* JADX WARN: Code duplicated, block: B:195:0x0469 A[Catch: all -> 0x0475, TRY_LEAVE, TryCatch #2 {all -> 0x0475, blocks: (B:192:0x0448, B:194:0x0452, B:195:0x0469), top: B:264:0x0448 }] */
    /* JADX WARN: Code duplicated, block: B:203:0x04ab  */
    /* JADX WARN: Code duplicated, block: B:206:0x04c9  */
    /* JADX WARN: Code duplicated, block: B:208:0x04d7  */
    /* JADX WARN: Code duplicated, block: B:220:0x0511  */
    /* JADX WARN: Code duplicated, block: B:223:0x051d  */
    /* JADX WARN: Code duplicated, block: B:225:0x0523  */
    /* JADX WARN: Code duplicated, block: B:228:0x052d  */
    /* JADX WARN: Code duplicated, block: B:232:0x0545  */
    /* JADX WARN: Code duplicated, block: B:235:0x054f  */
    /* JADX WARN: Code duplicated, block: B:237:0x0559  */
    /* JADX WARN: Code duplicated, block: B:239:0x055f  */
    /* JADX WARN: Code duplicated, block: B:243:0x056a A[LOOP:13: B:242:0x0568->B:243:0x056a, LOOP_END] */
    /* JADX WARN: Code duplicated, block: B:247:0x05b3  */
    /* JADX WARN: Code duplicated, block: B:268:0x0419 A[EXC_TOP_SPLITTER, SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:300:0x03d1 A[SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:301:0x05c5 A[SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:302:0x040b A[SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:303:0x041d A[SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:304:0x0452 A[SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:305:0x017c A[SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:310:0x0400 A[SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:311:0x058c A[SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:315:0x0587 A[SYNTHETIC] */
    /* JADX WARN: Code duplicated, block: B:321:0x04f3 A[SYNTHETIC] */
    /* JADX WARN: Multi-variable type inference failed */
    @Override // defpackage.qi
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final /* synthetic */ defpackage.tj a(boolean r29, java.util.List r30, java.util.Map r31, java.util.Map r32, java.util.Map r33, defpackage.aaas r34, java.util.List r35) {
        /*
            Method dump skipped, instruction units count: 1574
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.tk.a(boolean, java.util.List, java.util.Map, java.util.Map, java.util.Map, aaas, java.util.List):tj");
    }

    public final void b() {
        tj tjVar;
        toString();
        try {
            Trace.beginSection(toString().concat("#disconnect"));
            synchronized (this.c) {
                if (this.d) {
                    tjVar = null;
                } else {
                    this.d = true;
                    zm zmVar = this.l;
                    if (zmVar != null) {
                        zmVar.close();
                    }
                    Surface surfaceA = this.a.a();
                    if (surfaceA != null) {
                        surfaceA.release();
                    }
                    tjVar = this.e;
                }
            }
            if (this.b && tjVar != null) {
                Objects.toString(tjVar);
                if (((adtr) this.m.k(f, new agu(tjVar, (advm) null, 1))) == null) {
                    Log.e("CXCP", this + "#close: awaitStarted on last repeating request timed out, lastSingleRepeatingRequestSequence = " + tjVar);
                }
            }
            Trace.endSection();
        } catch (Throwable th) {
            Trace.endSection();
            throw th;
        }
    }

    public final String toString() {
        return "Camera2CaptureSequenceProcessor-" + this.k;
    }
}
