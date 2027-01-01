"""Serre les plans des iles (LZMA), lus par world/Serre.java : la taille (4 octets), les reglages (1 octet), les donnees. Usage : python3 tools/serre.py fichier.bin.gz ... (ecrit fichier.bin.lz)."""
import gzip, lzma, os, struct, sys
def serre(d, essais=((2, 0, 0), (0, 0, 0), (0, 0, 1))):
    L = []
    for lc, lp, pb in essais: L.append((lzma.compress(d, format=lzma.FORMAT_RAW, filters=[dict(id=lzma.FILTER_LZMA1, preset=9 | lzma.PRESET_EXTREME, dict_size=1 << 26, lc=lc, lp=lp, pb=pb, nice_len=273)]), lc+9*(lp+5*pb)))
    c, r = min(L, key=lambda q: len(q[0])); return struct.pack(">IB", len(d), r)+c
def ouvre(b):
    n, r = struct.unpack(">IB", b[:5]); return lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=[dict(id=lzma.FILTER_LZMA1, dict_size=1 << 26, lc=r % 9, lp=r//9 % 5, pb=r//45)]).decompress(b[5:])[:n]
if __name__ == "__main__":
    for f in sys.argv[1:]: d = gzip.decompress(open(f, "rb").read()); b = serre(d); g = f.replace(".gz", ".lz"); open(g, "wb").write(b); print(f, os.path.getsize(f), "->", len(b))
