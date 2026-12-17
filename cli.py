"""Terminalda bir ssenarini hesabla və istəyə görə nəticəni SVG kimi saxla."""
import argparse
from dataclasses import replace
from rich.console import Console
from model import CASES, minimum, exposure, simulate, brentq

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',type=int,choices=range(1,6),default=2)
    parser.add_argument('--temp',type=float)
    parser.add_argument('--load',type=float)
    parser.add_argument('--svg',help='Terminal çıxışını saxla')
    args=parser.parse_args()
    label=list(CASES)[args.case-1]
    p=replace(CASES[label],**{k:v for k,v in vars(args).items()
                              if k in ('temp','load') and v is not None})
    c,t,x=minimum(p)
    df=simulate(p)
    console=Console(width=70,record=bool(args.svg))
    console.print(f'[bold cyan]Streeter–Phelps[/]     {label}     {p.temp:g} °C     L₀ = {p.load:g} mq/L')
    console.print(f'Minimum DO         [bold green]{c:8.3f} mq/L[/]       Vaxt     {t:6.3f} gün')
    console.print(f'Kritik məsafə      [bold green]{x:8.3f} km[/]         DO < 5   {exposure(p)[2]:6.3f} gün')
    console.print(f'RK45 fərqi         {df.error.max():.3e} mq/L')
    critical=brentq(lambda l:minimum(replace(p,load=l))[0]-5,0,100)
    console.print(f'[cyan]5 mq/L minimuma uyğun L₀ = {critical:.3f} mq/L[/]')
    if c<0:
        console.print('[red]Mənfi DO fiziki cəhətdən etibarsızdır.[/]')
    if args.svg:
        console.save_svg(args.svg,title='Python / cli.py')

if __name__=='__main__':
    main()
