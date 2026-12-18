# rafmhetu

Module sederhana untuk koneksi ke Hetu (Trino JDBC) dan menjalankan SQL, hasilnya
langsung berupa `polars.DataFrame`.

## Install

Dari dalam folder ini (yang berisi `pyproject.toml`), jalankan dari environment
Python yang sama dengan yang Anda pakai menjalankan script:

```bash
python -m pip install -e .
```

Flag `-e` (editable) membuat perubahan pada kode langsung berlaku tanpa install ulang.
Kalau tidak butuh itu, cukup `python -m pip install .`.

Untuk mencopot:

```bash
python -m pip uninstall rafmhetu -y
```

## Pemakaian

```python
from rafmhetu import connect

hetu = connect("bayu_a_jayawardana", "YOUR_PASSWORD", "hui_fin_mra")
print(hetu.sql("SHOW TABLES IN abt"))
print(hetu.sql("SELECT * FROM abt.some_table LIMIT 10"))
hetu.close()
```

Atau pakai context manager supaya koneksi otomatis ditutup:

```python
from rafmhetu import connect

with connect("bayu_a_jayawardana", "YOUR_PASSWORD", "hui_fin_mra") as hetu:
    print(hetu.sql("SHOW TABLES IN abt"))
```

## Konfigurasi

Nilai default (`JAVA_HOME`, path JDBC jar, URL) ada di bagian atas
`rafmhetu/__init__.py`. Ubah sekali di situ, atau override saat memanggil `connect()`:

```python
hetu = connect(
    "user", "password", "tenant",
    jdbc_jar=r"D:\lain\driver.jar",
    url="jdbc:trino://host:port/catalog/schema?serviceDiscoveryMode=hsfabric",
    ssl=False,
)
```

Butuh properti JDBC tambahan? Pakai `extra_props={"key": "value"}`.

## Prasyarat

- Java (JDK 17 sesuai default `JAVA_HOME`)
- File JDBC jar Hetu/Trino
- `pip install jaydebeapi polars` (otomatis terpasang saat install package ini)
