"""
rafmhetu.py — module sederhana untuk koneksi ke Hetu (Trino JDBC) dan menjalankan SQL.

Contoh pemakaian:

    from rafmhetu import connect

    hetu = connect("user", "password", "tenant")
    df = hetu.sql("SELECT * FROM abt.some_table LIMIT 10")
    print(df)

    # atau pakai context manager supaya koneksi otomatis ditutup
    with connect("user", "password", "tenant") as hetu:
        tables = hetu.sql("SHOW TABLES IN abt")
        print(tables)
"""

import os
import jaydebeapi
import polars as pl


# ---------------------------------------------------------------------------
# Konfigurasi default — sesuaikan sekali di sini, atau override saat connect()
# ---------------------------------------------------------------------------
DEFAULT_JAVA_HOME = r"C:\Program Files\Java\jdk-17"
DEFAULT_DRIVER_CLASS = "io.trino.jdbc.TrinoDriver"
DEFAULT_URL = "jdbc:trino://10.51.134.57:29902/hive/default?serviceDiscoveryMode=hsfabric"
DEFAULT_JDBC_JAR = (
    r"C:\Users\bayujay\OneDrive - PT Telekomunikasi Selular\Documents"
    r"\Network Usage and Billing\workspace"
    r"\hetu-jdbc-453-h0.cbu.mrs.360.r9 (2).jar"
)


def _ensure_java_home(java_home: str) -> None:
    """Set JAVA_HOME dan pastikan folder bin-nya ada di PATH."""
    if java_home:
        os.environ["JAVA_HOME"] = java_home
        bin_path = os.path.join(java_home, "bin")
        if bin_path not in os.environ.get("PATH", ""):
            os.environ["PATH"] = bin_path + os.pathsep + os.environ.get("PATH", "")


class HetuConnection:
    """Wrapper tipis di atas koneksi jaydebeapi ke Trino/Hetu."""

    def __init__(
        self,
        user: str,
        password: str,
        tenant: str,
        *,
        url: str = DEFAULT_URL,
        driver_class: str = DEFAULT_DRIVER_CLASS,
        jdbc_jar: str = DEFAULT_JDBC_JAR,
        java_home: str = DEFAULT_JAVA_HOME,
        ssl: bool = True,
        extra_props: dict | None = None,
    ):
        _ensure_java_home(java_home)

        props = {
            "user": user,
            "password": password,
            "tenant": tenant,
            "SSL": "true" if ssl else "false",
        }
        if extra_props:
            props.update(extra_props)

        self._conn = jaydebeapi.connect(driver_class, url, props, jdbc_jar)

    def sql(self, query: str) -> pl.DataFrame:
        """
        Jalankan query SQL dan kembalikan hasilnya sebagai polars DataFrame.

        Untuk statement yang tidak mengembalikan baris (mis. CREATE/INSERT),
        akan mengembalikan DataFrame kosong.
        """
        cur = self._conn.cursor()
        try:
            cur.execute(query)

            # Statement tanpa result set (INSERT/CREATE/dll) tidak punya description
            if cur.description is None:
                return pl.DataFrame()

            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            return pl.DataFrame(rows, schema=columns, orient="row")
        finally:
            cur.close()

    def close(self) -> None:
        """Tutup koneksi."""
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    # -- dukungan context manager --------------------------------------
    def __enter__(self) -> "HetuConnection":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()


def connect(
    user: str,
    password: str,
    tenant: str,
    *,
    url: str = DEFAULT_URL,
    driver_class: str = DEFAULT_DRIVER_CLASS,
    jdbc_jar: str = DEFAULT_JDBC_JAR,
    java_home: str = DEFAULT_JAVA_HOME,
    ssl: bool = True,
    extra_props: dict | None = None,
) -> HetuConnection:
    """
    Buat koneksi ke Hetu.

    Parameter wajib:
        user, password, tenant

    Parameter opsional (punya default di atas):
        url, driver_class, jdbc_jar, java_home, ssl, extra_props
    """
    return HetuConnection(
        user,
        password,
        tenant,
        url=url,
        driver_class=driver_class,
        jdbc_jar=jdbc_jar,
        java_home=java_home,
        ssl=ssl,
        extra_props=extra_props,
    )
