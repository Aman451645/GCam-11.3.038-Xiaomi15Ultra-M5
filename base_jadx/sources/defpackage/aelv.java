package defpackage;

/* JADX INFO: compiled from: PG */
/* JADX INFO: loaded from: classes.dex */
public final class aelv extends aech implements aecs {
    public final aech a;
    public final aebf b;
    public final Object c;
    private final /* synthetic */ aecs d;
    private final int e;
    private final aarl f;

    /* JADX WARN: Multi-variable type inference failed */
    public aelv(aech aechVar, int i) {
        aecs aecsVar = aechVar instanceof aecs ? (aecs) aechVar : null;
        this.d = aecsVar == null ? aecp.a : aecsVar;
        this.a = aechVar;
        this.e = i;
        this.b = new aebf(0, aebi.a);
        this.f = new aarl((byte[]) null);
        this.c = new Object();
    }

    private final boolean i() {
        synchronized (this.c) {
            aebf aebfVar = this.b;
            if (aebfVar.b >= this.e) {
                return false;
            }
            aebfVar.c();
            return true;
        }
    }

    @Override // defpackage.aech
    public final void a(advq advqVar, Runnable runnable) {
        Runnable runnableE;
        this.f.x(runnable);
        if (this.b.b >= this.e || !i() || (runnableE = e()) == null) {
            return;
        }
        try {
            aelu aeluVar = new aelu(this, runnableE);
            aech aechVar = this.a;
            try {
                aechVar.a(this, aeluVar);
            } catch (Throwable th) {
                throw new aecv(th, aechVar, this);
            }
        } catch (Throwable th2) {
            this.b.a();
            throw th2;
        }
    }

    @Override // defpackage.aecs
    public final void c(long j, aebs aebsVar) {
        this.d.c(j, aebsVar);
    }

    public final Runnable e() {
        while (true) {
            aarl aarlVar = this.f;
            Runnable runnable = (Runnable) aarlVar.v();
            if (runnable != null) {
                return runnable;
            }
            synchronized (this.c) {
                aebf aebfVar = this.b;
                aebfVar.a();
                if (aarlVar.u() == 0) {
                    return null;
                }
                aebfVar.c();
            }
        }
    }

    @Override // defpackage.aech
    public final void f(advq advqVar, Runnable runnable) {
        Runnable runnableE;
        this.f.x(runnable);
        if (this.b.b >= this.e || !i() || (runnableE = e()) == null) {
            return;
        }
        try {
            this.a.f(this, new aelu(this, runnableE));
        } catch (Throwable th) {
            this.b.a();
            throw th;
        }
    }

    @Override // defpackage.aecs
    public final aedb h(long j, Runnable runnable, advq advqVar) {
        return this.d.h(j, runnable, advqVar);
    }

    @Override // defpackage.aech
    public final String toString() {
        return this.a + ".limitedParallelism(" + this.e + ')';
    }
}
