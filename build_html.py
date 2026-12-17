from pathlib import Path
from plotly.offline import get_plotlyjs
from model import monte_carlo
html=Path('ui.html').read_text(encoding='utf8')
html=html.replace('/*MC*/',monte_carlo().DO_min.to_json(orient="values",double_precision=12))
Path('Simulation.html').write_text(html.replace('/*PLOTLY*/',get_plotlyjs()),encoding='utf8')
