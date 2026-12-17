import re,os
p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"main.tex")
with open(p,"r",encoding="utf-8") as f:text=f.read()
pat=re.compile(r"(\\begin\{longtable\}\[\]\{@\{\}([lcr]+)@\{\}\})(.*?)(\\end\{longtable\})",re.S)
def fix(m):
    begin,cols,body,end=m.group(1),m.group(2),m.group(3),m.group(4)
    n=max(1,len(cols))
    width=0.88/float(n)
    def cell(mm):
        return mm.group(1)+("{:.4f}".format(width))+"\\columnwidth}"
    body=re.sub(r"(\\begin\{minipage\}\[[bt]\]\{)[^}]+\}",cell,body)
    return "\\begingroup\n\\small\n"+begin+body+end+"\n\\endgroup"
text,count=pat.subn(fix,text)
if count<5:raise SystemExit("Expected table blocks were not found; no PDF should be built.")
anchor="\\begin{document}"
text=text.replace(anchor,"\\setlength{\\tabcolsep}{4pt}\n"+anchor,1)
with open(p,"w",encoding="utf-8") as f:f.write(text)
print("Adjusted",count,"LaTeX long tables to wrapped, near-page-width columns.")

