import asyncio
from pathlib import Path

import typer

from .engine import run_scan
from .models import ScanRequest
app=typer.Typer(help="Passive SiteGuard website audit.")
@app.command()
def scan(url: str=typer.Argument(...),country: list[str]=typer.Option(["IT","EU"],"--country"),business_type: str=typer.Option("business","--business-type"),max_pages: int=typer.Option(8,min=1,max=20),out: Path=typer.Option(Path("siteguard-report.json"),"--out")):
    report=asyncio.run(run_scan(ScanRequest(url=url,countries=country,business_type=business_type,max_pages=max_pages)))
    out.write_text(report.model_dump_json(indent=2),encoding="utf-8"); typer.echo(f"Report saved to {out.resolve()}")
if __name__=="__main__": app()
