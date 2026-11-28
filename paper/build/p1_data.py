# Data access for the ecosystem paper. Every number in the text is read from the two runs' analysis files.
import os, json, re
import numpy as np, pandas as pd
SCH = '/workspace/oroboro-metastasis-ecosystem'; BIO = '/workspace/oroboro-metastasis-ecosystem-bio'
def rd(root, f): return pd.read_csv(os.path.join(root, 'data/analysis', f))
SA = rd(SCH, 'arm_summary.csv').set_index('arm'); BA = rd(BIO, 'arm_summary.csv').set_index('arm')
SC = rd(SCH, 'comparisons.csv'); BC = rd(BIO, 'comparisons.csv')
def cmp_(df, label):
    r = df[df.label == label]; assert len(r) == 1, label; return r.iloc[0]
SL = rd(SCH, 'locked_edges.csv').set_index('arm'); BL = rd(BIO, 'locked_edges.csv').set_index('arm')
SCL = rd(SCH, 'spatial_clusters.csv').set_index('arm'); BCL = rd(BIO, 'spatial_clusters.csv').set_index('arm')
SSH = rd(SCH, 'shock_effects.csv'); BSH = rd(BIO, 'shock_effects.csv')
SK = json.load(open(os.path.join(SCH, 'data/analysis/stage2_key.json'))); BK = json.load(open(os.path.join(BIO, 'data/analysis/stage2_key.json')))
STR = rd(SCH, 'trajectory_regimes.csv'); BTR = rd(BIO, 'trajectory_regimes.csv')
FIT = rd(BIO, 'fit_bio_vs_schematic.csv').set_index('arm'); FS = rd(BIO, 'first_site_heldout.csv')
PAIR = rd(BIO, 'bio_vs_schematic_paired.csv').set_index('arm'); EFF = rd(BIO, 'effects_bio_vs_schematic.csv')
CSY = rd(BIO, 'carpet_synchrony.csv').set_index('arm'); CEF = rd(BIO, 'carpet_effects.csv'); CSV_ = rd(BIO, 'carpet_sync_vs_outcome.csv'); CSH = rd(BIO, 'carpet_share_changes.csv')
SHD = rd(BIO, 'shade_band_distribution.csv'); SHT = rd(BIO, 'shade_transitions.csv'); SHL = rd(BIO, 'shade_levy_by_band.csv').set_index('arm')
SHO = rd(BIO, 'shade_by_outcome.csv'); SHV = rd(BIO, 'shade_voxel_bands.csv'); SHR = json.load(open(os.path.join(BIO, 'data/analysis/shade_reconciliation.json')))
TUNE = json.load(open(os.path.join(BIO, 'params/bio_couplings_tuned.json'))); TH = pd.read_csv(os.path.join(BIO, 'data/tune/tune_history.csv')); TR = pd.read_csv(os.path.join(BIO, 'data/tune/tune_rescore.csv'))
PROPS = json.load(open(os.path.join(BIO, 'params/organ_properties.json')))
SMID = json.load(open(os.path.join(SCH, 'midi/encoding_summary.json'))); BMID = json.load(open(os.path.join(BIO, 'midi/encoding_summary.json'))); CMID = json.load(open(os.path.join(BIO, 'midi/carpet_encoding_summary.json')))
SPRE = open(os.path.join(SCH, 'data/preflight_status.txt')).read().splitlines()[0]; BPRE = open(os.path.join(BIO, 'data/preflight_status.txt')).read().splitlines()[0]
GUARD = json.load(open(os.path.join(BIO, 'data/protected_dirs_check.json')))
import sys; sys.path.insert(0, os.path.join(BIO, 'code'))
import cilia as CIL
ORG = ['bone', 'lung', 'liver', 'lymph', 'brain', 'skin', 'peritoneum']
TYPES = ['Prostate', 'ER+ Breast', 'Lung', 'Melanoma', 'Colorectal']
# formatting
def f3(x): return f'{x:.3f}'
def f2(x): return f'{x:.2f}'
def f1(x): return f'{x:.1f}'
def sg(x, d=3):
    t = f'{x:+.{d}f}'
    if float(t) == 0: return f'{0:.{d}f}'
    return t.replace('-', '−')
def ci(lo, hi, d=3): return f'{lo:.{d}f}–{hi:.{d}f}'.replace('-0', '−0') if False else f'{lo:.{d}f} to {hi:.{d}f}'.replace('-', '−')
def pci(r, k, d=3): return f'{r[k]:.{d}f} ({r[k+"_lo"]:.{d}f}–{r[k+"_hi"]:.{d}f})'
def dci(r, k, d=3): return f'{sg(r[k], d)} ({ci(r[k+"_lo"], r[k+"_hi"], d)})'
def cnt(x): return f'{int(round(x)):,}'
def pct(x, d=1): return f'{100*x:.{d}f}%'
def trans(arm):
    t = SHT[SHT.arm == arm].groupby(['frm', 'to'])['n'].sum().unstack(fill_value=0)
    t = t.div(t.sum(axis=1), axis=0); return t.reindex(['dark', 'quiet', 'active', 'overt', 'new'])[['dark', 'quiet', 'active', 'overt']].fillna(0)
