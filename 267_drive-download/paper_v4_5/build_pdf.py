from pathlib import Path
import re,subprocess,json

HERE=Path(__file__).resolve().parent
subprocess.check_call(['pandoc','manuscript.md','--standalone','--filter','pandoc-citeproc',
    '--bibliography=references.bib','--include-in-header=layout.tex',
    '-V','documentclass=article','-V','fontsize=10pt','-V','papersize=a4',
    '-V','geometry:margin=18mm','-V','mainfont=Times New Roman','-V','sansfont=Arial',
    '-V','monofont=Consolas','--to=latex','-o','main.tex'],cwd=str(HERE))
text=(HERE/'main.tex').read_text(encoding='utf8')
text=text.replace(r'\addcontentsline{toc}{section}{References}',r'\addcontentsline{toc}{section}{References}'+'\n'+r'\small\setlength{\parskip}{3pt}',1)

text=text.replace(r'\textbf{Table 6.',r'\ReserveSpace{180pt}'+'\n'+r'\textbf{Table 6.',1)
text=text.replace(r'\section{Appendix D.',r'\clearpage'+'\n'+r'\section{Appendix D.',1)
def resize(m):
    block=m.group(0)
    n=len(re.findall(r'[lcr]',m.group(1)))
    # Reserve physical tabular spacing before splitting the remaining line width.
    # Every row receives the same widths as its header.
    i=[0]
    def mini(mm):
        j=i[0]%n;i[0]+=1
        frac=(.27 if j==0 else .73/(n-1)) if n<=5 else 1./n
        return mm.group(1)+'{'+('%.6f'%frac)+r'\dimexpr\linewidth-'+str(6*(n-1))+r'pt\relax}'
    return re.sub(r'(\\begin\{minipage\}\[[bt]\])\{[0-9.]+\\columnwidth\}',mini,block)
text=re.sub(r'\\begin\{longtable\}\[\]\{@\{\}([lcr]+)@\{\}\}.*?\\end\{longtable\}',resize,text,flags=re.S)
# A manually numbered figure caption is already in the manuscript; keep a single label.
(HERE/'main.tex').write_text(text,encoding='utf8')
for run in range(2):
    with (HERE/('xelatex_pass'+str(run+1)+'.txt')).open('w',encoding='utf8') as f:
        subprocess.check_call(['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','main.tex'],cwd=str(HERE),stdout=f,stderr=subprocess.STDOUT)
print('PDF generated with resolved citeproc bibliography and fixed table widths.')
