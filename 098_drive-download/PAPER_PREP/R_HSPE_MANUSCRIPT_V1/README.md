# R-HSPE manuscript delivery

Read FINAL_WRITING_REPORT.md and MANUSCRIPT_QA_REPORT.md first. All files belong to the verified DCDLP-main repository. Historical test scalars are cited, but no sealed test data were loaded or evaluated.

## Writing-only reproduction

Use an environment with numpy, scipy, matplotlib, python-docx, Pillow and PyMuPDF. Configure the existing Pandoc path in scripts/assemble_manuscript.py if needed. Run scripts/collect_evidence.py, scripts/theory_and_figures.py, then scripts/assemble_manuscript.py from this directory. Compile main.tex with an existing LaTeX installation and BibTeX; do not run training scripts. On Windows, scripts/render_word.ps1 exports the DOCX readonly using installed Word. scripts/finalize_delivery.py generates audits and the delivery inventory after the compiled and Word review PDFs exist in qa/.

The code paths in the workspace audit point to historical implementation files for inspection only. No script in this directory starts a training job. Figures are original constructions, not copied publisher artwork. The author should review evidence limitations before choosing a venue or submission claims.
