package defpackage;

import java.io.InputStream;

/* JADX INFO: compiled from: PG */
/* JADX INFO: loaded from: classes3.dex */
final class adpz implements adqq {
    public final adqa a;
    private final adbg b;
    private final abga c;

    public adpz(adqa adqaVar, abga abgaVar, adbg adbgVar) {
        this.a = adqaVar;
        this.c = abgaVar;
        this.b = adbgVar;
        adbgVar.d(new adpy(this, 0), zuj.INSTANCE);
    }

    @Override // defpackage.adqq
    public final void a(adfi adfiVar) {
        int i = adsu.a;
        adqa adqaVar = this.a;
        adcp adcpVar = null;
        try {
            if (adfiVar.g()) {
                this.c.b();
            } else {
                adqaVar.d = true;
                this.c.a();
                adfi adfiVarE = adfi.c.e("RPC cancelled");
                addp addpVar = adco.a;
                adcpVar = new adcp(adfiVarE);
            }
        } finally {
            this.b.j(null);
        }
    }

    @Override // defpackage.adqq
    public final void b() {
        int i = adsu.a;
        if (this.a.d) {
            return;
        }
        this.c.c();
    }

    @Override // defpackage.adre
    public final void d(adrd adrdVar) {
        int i = adsu.a;
        adqa adqaVar = this.a;
        if (adqaVar.d) {
            adlp.e(adrdVar);
            return;
        }
        while (true) {
            try {
                InputStream inputStreamG = adrdVar.g();
                if (inputStreamG == null) {
                    return;
                }
                try {
                    this.c.d(adqaVar.b.d.b(inputStreamG));
                    inputStreamG.close();
                } catch (Throwable th) {
                    adlp.f(inputStreamG);
                    throw th;
                }
            } catch (Throwable th2) {
                adlp.e(adrdVar);
                ynu.d(th2);
                throw new RuntimeException(th2);
            }
        }
    }

    @Override // defpackage.adre
    public final void e() {
        int i = adsu.a;
        if (this.a.d) {
            return;
        }
        this.c.e();
    }
}
