# Build the ecosystem paper: DOCX -> PDF (LibreOffice), full-text Markdown and plain text, with a persona-phrase scan.
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p4b_content as X
import p2_render as R
import p1_data as D
OUT = '/workspace/study-writeup/ecosystem'; NAME = 'Concurrent_3D_Metastasis_Ecosystem_Bio_Grounded'
# sanity: non-seed-wave shocks have colonisation intervals containing zero
S = D.SSH.set_index(['arm', 'shock'])
for a in ('C_OFF', 'C_ON'):
    for s in ('inflammation', 'perm_shift', 'immune_dip', 'param_jump'):
        r = S.loc[(a, s)]; assert r.colonize_lo <= 0 <= r.colonize_hi, (a, s)
    assert S.loc[(a, 'seed_wave')].colonize_lo > 0
R.render_docx(f'{OUT}/{NAME}.docx', X.TITLE, X.AUTHOR, X.META)
R.to_pdf(f'{OUT}/{NAME}.docx', OUT)
md = R.render_md(X.TITLE, X.AUTHOR, X.META, lambda p: 'figures/' + os.path.basename(p)); open(f'{OUT}/{NAME}.md', 'w').write(md)
txt = R.render_txt(X.TITLE, X.AUTHOR, X.META); open(f'{OUT}/{NAME}.txt', 'w').write(txt)
hits = R.persona_scan(md) + R.persona_scan(txt)
pages = int([l for l in subprocess.check_output(['pdfinfo', f'{OUT}/{NAME}.pdf']).decode().splitlines() if l.startswith('Pages')][0].split()[-1])
print('pages', pages, 'figures', R.FIGN[0], 'tables', R.TABN[0], 'refs', len(R.ORDER), 'persona_hits', hits)
