"""main.tex içindeki \\input{...} satırlarını özyinelemeli açar → tek dosya (Springer gönderimi)."""
import os, re, sys

kok = os.path.abspath(sys.argv[1])          # paper/
giris = os.path.join(kok, "main.tex")
cikis = os.path.join(kok, "main_tek.tex")
RX = re.compile(r"\\input\{([^}]+)\}")


def ac(yol, temel, derinlik=0):
    assert derinlik < 10, yol
    metin = open(yol, encoding="utf-8").read()
    out = []
    for satir in metin.splitlines(keepends=True):
        if satir.lstrip().startswith("%"):
            out.append(satir); continue
        def degistir(m):
            ad = m.group(1)
            hedef = os.path.normpath(os.path.join(temel, ad))
            if not hedef.endswith(".tex"):
                hedef += ".tex"
            if not os.path.exists(hedef):  # şablon/sistem dosyası: dokunma
                return m.group(0)
            # iç içe \input yolları (sections/ altından ../figures/) LaTeX'te main.tex dizinine göredir
            # \input'tan sonra satırın kalanı (genelde yalnız "\n") gelir; dosyanın son satır sonunu atınca
            # boş satır (= \par) oluşmaz ve yorum yeni satır sonunu yutmaz.
            return f"%>>> {ad}\n" + ac(hedef, temel, derinlik + 1).rstrip("\n")
        out.append(RX.sub(lambda m: degistir(m), satir))
    return "".join(out)


metin = ac(giris, kok)
open(cikis, "w", encoding="utf-8").write(metin)
kalan = [m.group(1) for m in RX.finditer(metin)
         if not any(l.lstrip().startswith("%") for l in [metin[metin.rfind("\n", 0, m.start()) + 1:m.start()]])]
print("yazildi:", cikis, "| acilmamis \\input:", kalan)
