"""Normalize grocery package prices to comparable base units."""
from __future__ import annotations
import argparse
from decimal import Decimal, DecimalException, InvalidOperation
import json
from pathlib import Path

UNITS={"g":("mass",Decimal("1"),"g"),"kg":("mass",Decimal("1000"),"g"),"ml":("volume",Decimal("1"),"ml"),"l":("volume",Decimal("1000"),"ml"),"ea":("count",Decimal("1"),"ea"),"pcs":("count",Decimal("1"),"ea")}
def number(value,label):
    try: n=Decimal(str(value))
    except (InvalidOperation,ValueError) as exc: raise ValueError(f"{label} must be numeric") from exc
    if not n.is_finite() or n<=0: raise ValueError(f"{label} must be finite and positive")
    if abs(n.adjusted()) > 1000 or len(n.as_tuple().digits) > 1000:
        raise ValueError(f"{label} is outside the supported magnitude or precision (1000 decimal places/digits)")
    return n

def compare(products: list[dict]) -> list[dict]:
    if not isinstance(products,list): raise ValueError("products must be a list")
    if not products: raise ValueError("at least one product is required")
    rows=[]; dimensions=set()
    for index,item in enumerate(products, start=1):
        if not isinstance(item,dict): raise ValueError(f"product {index} must be an object")
        name=item.get("name")
        if not isinstance(name,str) or not name.strip(): raise ValueError("each product needs a name")
        unit=str(item.get("unit"," ")).strip().lower()
        if unit not in UNITS: raise ValueError(f"unsupported unit: {unit}")
        dimension,factor,base=UNITS[unit]; dimensions.add(dimension)
        price=number(item.get("price"),f"price for {name}"); quantity=number(item.get("quantity"),f"quantity for {name}")
        try:
            base_quantity=quantity*factor
            unit_price=price/base_quantity
        except DecimalException as exc:
            raise ValueError(f"price/quantity ratio for {name} exceeds supported precision") from exc
        rows.append({"name":name.strip(),"package_price":format(price,"f"),"package_quantity":format(quantity,"f"),"unit":unit,"base_unit":base,"base_quantity":base_quantity,"unit_price":unit_price})
    if len(dimensions)!=1: raise ValueError("products must use compatible dimensions (mass, volume, or count)")
    rows.sort(key=lambda row:(row["unit_price"],row["name"].casefold()))
    for row in rows:
        try:
            row["unit_price"]=format(row["unit_price"].quantize(Decimal("0.0001")),"f")
        except DecimalException as exc:
            raise ValueError("price/quantity ratio exceeds supported precision") from exc
    return rows

def main(argv: list[str] | None = None):
    parser=argparse.ArgumentParser(description="Compare package prices after converting compatible units.")
    parser.add_argument("input",type=Path); args=parser.parse_args(argv)
    try: rows=compare(json.loads(args.input.read_text(encoding="utf-8"))["products"])
    except (OSError,UnicodeError,json.JSONDecodeError,KeyError,TypeError,ValueError) as exc:
        print(json.dumps({"ok":False,"error":str(exc)},ensure_ascii=False)); return 2
    print(json.dumps({"ok":True,"unit_price_basis":f"per {rows[0]['base_unit']}","products":rows},indent=2,ensure_ascii=False)); return 0

if __name__=="__main__": raise SystemExit(main())
