# Grocery Unit Price

Compare product package prices per gram, milliliter, or item. Mass units (`g`, `kg`), volume units (`ml`, `l`), and counts (`ea`, `pcs`) can be compared within their own dimension. No network access is used; taxes, shipping, and currency conversion are not included.

Input JSON must be an object whose `products` field is a list of product objects. Invalid product collections or entries return a JSON error with exit code 2.

Input JSON:

```json
{"products":[{"name":"Rice A","price":"4.50","quantity":"500","unit":"g"},{"name":"Rice B","price":"8.00","quantity":"1","unit":"kg"}]}
```

```powershell
py -3.12 .\grocery_unit_price.py .\products.json
py -3.12 -m unittest discover -s tests -v
```

Prices and quantities must be finite positive numbers. Products from different dimensions cannot be ranked together. Results sort by unrounded unit price and display four decimals.

To keep JSON output bounded, each price and quantity supports up to 1000 significant digits and a decimal magnitude from `1e-1000` through values below `1e1001`. Inputs whose price-to-quantity ratio cannot be represented at the tool's display precision return an error.
