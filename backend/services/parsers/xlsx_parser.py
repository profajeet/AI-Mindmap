import io

import pandas as pd


def parse(content: bytes, filename: str) -> dict:
    buf = io.BytesIO(content)
    xl = pd.ExcelFile(buf, engine="openpyxl")
    sheets = xl.sheet_names[:5]

    sections = []
    for sheet in sheets:
        df = pd.read_excel(xl, sheet_name=sheet)
        if df.empty:
            continue
        lines = []
        lines.append(f"Columns: {', '.join(str(c) for c in df.columns)}")
        dtypes = ", ".join(f"{c}: {t}" for c, t in df.dtypes.items())
        lines.append(f"Types: {dtypes}")
        try:
            desc = df.describe(include="all").to_string()
            lines.append(f"Stats:\n{desc}")
        except Exception:
            pass
        preview = df.head(30).to_string(index=False)
        lines.append(f"Preview:\n{preview}")
        sections.append({"heading": sheet, "text": "\n".join(lines)})

    title = filename.rsplit(".", 1)[0] if "." in filename else filename
    return {"source_type": "xlsx", "title": title, "sections": sections}
