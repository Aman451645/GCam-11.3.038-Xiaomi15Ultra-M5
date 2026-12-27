package defpackage;

import java.util.concurrent.atomic.AtomicBoolean;

/* JADX INFO: compiled from: PG */
/* JADX INFO: loaded from: classes3.dex */
final class adse implements aehc {
    private final /* synthetic */ int $cid;
    final /* synthetic */ Object a;
    final /* synthetic */ Object b;
    final /* synthetic */ Object c;
    final /* synthetic */ Object d;

    public adse(Object obj, Object obj2, Object obj3, Object obj4, int i) {
        this.$cid = i;
        this.a = obj;
        this.d = obj2;
        this.b = obj3;
        this.c = obj4;
    }

    /* JADX WARN: Code duplicated, block: B:17:0x005d  */
    /* JADX WARN: Code duplicated, block: B:40:0x00e9 A[PHI: r10
  0x00e9: PHI (r10v6 java.lang.Object) = (r10v2 java.lang.Object), (r10v12 java.lang.Object) binds: [B:39:0x00e7, B:26:0x0085] A[DONT_GENERATE, DONT_INLINE]] */
    /* JADX WARN: Code duplicated, block: B:43:0x0103  */
    /* JADX WARN: Type inference failed for: r9v15, types: [aehc, java.lang.Object] */
    @Override // defpackage.aehc
    public final Object a(Object obj, advm advmVar) throws adfj {
        adsd adsdVar;
        Object obj2;
        Object obj3;
        Object obj4;
        Object obj5;
        Object obj6;
        Object obj7;
        aenl aenlVar;
        Object obj8;
        Object obj9;
        if (this.$cid != 0) {
            adyo adyoVar = (adyo) this.a;
            if (!adyoVar.a) {
                adyoVar.a = true;
                Object objA = this.d.a(obj, advmVar);
                return objA != advt.a ? adtr.a : objA;
            }
            Object obj10 = this.b;
            Object obj11 = this.c;
            throw new adfj(adfi.k.e("Expected one " + ((String) obj10) + " for " + obj11 + " but received two"), null);
        }
        if (advmVar instanceof adsd) {
            adsdVar = (adsd) advmVar;
            int i = adsdVar.d;
            if ((i & Integer.MIN_VALUE) != 0) {
                adsdVar.d = i - Integer.MIN_VALUE;
            } else {
                adsdVar = new adsd(this, advmVar);
            }
        } else {
            adsdVar = new adsd(this, advmVar);
        }
        Object obj12 = adsdVar.b;
        advt advtVar = advt.a;
        int i2 = adsdVar.d;
        try {
            if (i2 != 0) {
                if (i2 == 1) {
                    obj3 = adsdVar.f;
                    obj4 = adsdVar.e;
                    obj2 = adsdVar.a;
                    aarh.ck(obj12);
                } else {
                    if (i2 == 2) {
                        obj = adsdVar.a;
                        aarh.ck(obj12);
                        obj6 = this.d;
                        obj7 = this.c;
                        adsdVar.a = obj;
                        aenlVar = (aenl) obj6;
                        adsdVar.e = aenlVar;
                        adsdVar.f = (adqa) obj7;
                        adsdVar.d = 3;
                        if (aenlVar.b(adsdVar) != advtVar) {
                            obj8 = obj;
                            obj9 = obj6;
                        }
                        return advtVar;
                    }
                    if (i2 != 3) {
                        throw new IllegalStateException("call to 'resume' before 'invoke' with coroutine");
                    }
                    obj7 = adsdVar.f;
                    obj9 = adsdVar.e;
                    obj8 = adsdVar.a;
                    aarh.ck(obj12);
                }
                try {
                    int i3 = adsu.a;
                    try {
                        ((adqa) obj7).d(obj8);
                        ((aenl) obj9).d();
                        return adtr.a;
                    } catch (Throwable th) {
                        throw th;
                    }
                } catch (Throwable th2) {
                    ((aenl) obj9).d();
                    throw th2;
                }
            }
            aarh.ck(obj12);
            if (((AtomicBoolean) this.a).compareAndSet(false, true)) {
                Object obj13 = this.d;
                Object obj14 = this.c;
                adsdVar.a = obj;
                aenl aenlVar2 = (aenl) obj13;
                adsdVar.e = aenlVar2;
                adsdVar.f = (adqa) obj14;
                adsdVar.d = 1;
                if (aenlVar2.b(adsdVar) != advtVar) {
                    obj2 = obj;
                    obj3 = obj14;
                    obj4 = obj13;
                }
            } else {
                obj5 = this.b;
                adsdVar.a = obj;
                adsdVar.e = null;
                adsdVar.f = null;
                adsdVar.d = 2;
                if (((aexm) obj5).b(adsdVar) != advtVar) {
                    obj6 = this.d;
                    obj7 = this.c;
                    adsdVar.a = obj;
                    aenlVar = (aenl) obj6;
                    adsdVar.e = aenlVar;
                    adsdVar.f = (adqa) obj7;
                    adsdVar.d = 3;
                    if (aenlVar.b(adsdVar) != advtVar) {
                        obj8 = obj;
                        obj9 = obj6;
                        int i4 = adsu.a;
                        ((adqa) obj7).d(obj8);
                        ((aenl) obj9).d();
                        return adtr.a;
                    }
                }
            }
            return advtVar;
            ((adey) obj3).b(new addu());
            ((aenl) obj4).d();
            obj = obj2;
            obj5 = this.b;
            adsdVar.a = obj;
            adsdVar.e = null;
            adsdVar.f = null;
            adsdVar.d = 2;
            if (((aexm) obj5).b(adsdVar) != advtVar) {
                obj6 = this.d;
                obj7 = this.c;
                adsdVar.a = obj;
                aenlVar = (aenl) obj6;
                adsdVar.e = aenlVar;
                adsdVar.f = (adqa) obj7;
                adsdVar.d = 3;
                if (aenlVar.b(adsdVar) != advtVar) {
                    obj8 = obj;
                    obj9 = obj6;
                    int i5 = adsu.a;
                    ((adqa) obj7).d(obj8);
                    ((aenl) obj9).d();
                    return adtr.a;
                }
            }
            return advtVar;
        } catch (Throwable th3) {
            ((aenl) obj4).d();
            throw th3;
        }
    }
}
