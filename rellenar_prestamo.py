import pandas as pd, sys
sys.path.insert(0, ".")
import volumen as V
f = V.OUT / "senales.csv"
d = pd.read_csv(f, keep_default_na=False, na_values=[""])
m = d.tipo.str.startswith(("CORTO", "VENTA")) & d["ibkr_fee_anual_pct"].isna() & (d.get("fecha_registro").notna())
for i in d[m].index:
    fee, av = V.prestamo_iborrowdesk(d.at[i, "ticker"])
    d.at[i, "ibkr_fee_anual_pct"], d.at[i, "ibkr_disponibles"] = fee, av
    print(d.at[i, "ticker"], fee, av)
d.to_csv(f, index=False)
