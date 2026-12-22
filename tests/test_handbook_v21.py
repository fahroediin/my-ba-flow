"""Shipped skills must match BA Handbook v2.10 (codes, templates, phase names)."""
import re

import build_plugin as B

OBSOLETE_TEMPLATES = re.compile(r'\bT-(01|02|03|10|13|15|17|20)\b')


def shipped_texts():
    paths = [B.REPO / 'README.md', B.REPO / '.claude-plugin' / 'plugin.json']
    for skill in B.SKILLS:
        paths += sorted((B.REPO / skill).rglob('*.md'))
    return {p.relative_to(B.REPO).as_posix(): p.read_text(encoding='utf-8') for p in paths}


def test_no_obsolete_template_codes():
    hits = {k: OBSOLETE_TEMPLATES.findall(t) for k, t in shipped_texts().items()}
    assert {k: v for k, v in hits.items() if v} == {}


def test_handbook_version_and_dead_url_gone():
    for name, text in shipped_texts().items():
        assert 'v1.13' not in text, name
        assert 'vercel.app' not in text, name


def test_phase_4_is_verification_and_validation():
    for name, text in shipped_texts().items():
        assert 'Design & Validation' not in text, name
    grooming = (B.REPO / 'ba-grooming' / 'SKILL.md').read_text(encoding='utf-8')
    assert 'Verification Checklist' in grooming and 'Validation Checklist' in grooming
    for item in ('Necessary', 'Singular', 'Unambiguous', 'Complete', 'Consistent', 'Feasible', 'Verifiable',
                 'Traceable', 'Prioritized'):
        assert f'**{item}**' in grooming, item


def test_reverse_engineering_uses_rv_codes_and_split_data_techniques():
    text = (B.REPO / 'reverse-engineering' / 'SKILL.md').read_text(encoding='utf-8')
    assert re.findall(r'\bRE-0\d', text) == []
    assert all(f'RV-0{n}' in text for n in range(1, 9))
    assert 'Data Modelling' in text and 'Data Mining' in text and 'Data Mining / Analysis' not in text


def test_requirement_classification_credits_babok():
    text = (B.REPO / 'requirement-elicitation' / 'SKILL.md').read_text(encoding='utf-8')
    assert 'ISO/IEC 29148 level' not in text
    assert 'BABOK v3 §2.3' in text
    assert 'confidentiality, integrity, non-repudiation, accountability, authenticity' in text


def test_change_request_approver_is_pm_and_sponsor():
    for skill in ('change-request', 'ba-handoff'):
        text = (B.REPO / skill / 'SKILL.md').read_text(encoding='utf-8')
        assert 'PM + Sponsor (Change Control Board)' in text, skill
        assert 'Change Advisory Board' not in text, skill


def test_no_em_dashes_in_shipped_docs():
    # stop-slop: no em dashes. Handbook copies and stop-slop's own bad-pattern examples are exempt.
    exempt = ('us-ac-writer/references/', 'stop-slop/references/')
    hits = [k for k, t in shipped_texts().items() if not k.startswith(exempt) and '—' in t]
    assert hits == []


def test_handbook_version_is_current():
    for name in ('README.md', '.claude-plugin/plugin.json'):
        assert re.findall(r'BA Handbook v(\d+\.\d+)', shipped_texts()[name]) == ['2.10'], name


def test_mrtm_threshold_counts_conditions_or_input_variables():
    """Bab 4.7.1, 5 dan 14: MRTM wajib bila lebih dari 3 kondisi/variabel input."""
    for name, text in shipped_texts().items():
        assert re.findall(r'(?:logic|decision) branches|>3 branches', text) == [], name
    for skill in ('ba-grooming', 'ba-handoff', 'change-request', 'requirement-elicitation'):
        text = (B.REPO / skill / 'SKILL.md').read_text(encoding='utf-8')
        assert 'conditions or input variables' in text, skill


def test_business_rules_use_brl_codes():
    """Handbook 2.4: aturan bisnis memakai BRL-, supaya tidak tertukar dengan BR- (business requirement)."""
    for name, text in shipped_texts().items():
        assert re.findall(r'\bR?RULE-(?:\d+|XX)', text) == [], name
    assert not re.search(r'\bBR-\d', shipped_texts()['product-onboarding/references/output-templates.md'])


def test_three_amigos_covers_every_story():
    """Handbook 2.6 §4.11.3: Three Amigos untuk setiap user story, bukan hanya yang kompleks."""
    for name, text in shipped_texts().items():
        assert not re.search(r'complex stories[^\n]*Three Amigos', text, flags=re.I), name
    for skill in ('ba-grooming', 'ba-handoff'):
        text = (B.REPO / skill / 'SKILL.md').read_text(encoding='utf-8')
        assert re.search(r'Three Amigos Sync[^\n]*every (?:user )?story', text), skill


def test_change_request_separates_user_requests_from_qa_findings():
    """Handbook 2.6 Rule P7-01 dan P7-03: permintaan User jadi CR, temuan QA diputuskan PM."""
    text = (B.REPO / 'change-request' / 'SKILL.md').read_text(encoding='utf-8')
    routing = text.split('## When this applies', 1)[1].split('## Pre-flight', 1)[0]
    assert 'however small' in routing and 'traceability' in routing
    assert 'Rule P7-03' in routing and 'PM decides' in routing
    assert 'UAT' in routing and 'defect' in routing
    assert '**Rule P7-03:**' in text


def skill(name):
    return (B.REPO / name / 'SKILL.md').read_text(encoding='utf-8')


def test_roles_match_the_team_structure():
    """Handbook 2.10: tidak ada BA Lead dan Steering Committee; Head of Product kini Head of Delivery."""
    for name, text in shipped_texts().items():
        assert not re.search(r'BA Lead|Steering Committee|Head of Product', text), name


def test_risk_escalation_uses_the_single_path():
    """Handbook 2.10 §7.5.2 dan §6.5.2: satu jalur eskalasi, tanpa tabel eskalasi sendiri."""
    text = skill('impact-analysis')
    assert '| Level | Score | Response |\n' in text.replace('\r\n', '\n')
    assert 'Head of BA + Head of PM + Head of Delivery' in text and 'Director' in text
    assert '6.5.2' in text


def test_nfr_categories_follow_iso_25010_2023():
    text = skill('requirement-elicitation')
    assert 'ISO/IEC 25010:2023' in text
    for name in ('Interaction Capability', 'Flexibility', 'Safety'):
        assert f'**{name}**' in text
    assert not re.search(r'\*\*(Usability|Portability)\*\*|maturity', text)


def test_approval_table_matches_chapter_4():
    """Handbook 2.10 §4.6 dan Rule QR-02."""
    text = skill('ba-handoff')
    for row in ('| User Stories + AC | Head of BA / Senior BA | Product Owner |',
                '| Business Requirements Document (BRD) | Head of BA + Dev Lead / Architect (technical review, Rule QR-02) | Business Stakeholder + Sponsor |',
                '| Product Requirements Document (PRD) | Head of BA + Tech Lead / Architect | Product Owner + Business Stakeholder / Sponsor |',
                '| Reverse Engineering results (As-Is) | Head of BA | Process Owner (Rule RV-06) |'):
        assert row in text, row


def test_ready_for_sprint_requires_product_owner_approval():
    for name in ('ba-grooming', 'ba-handoff'):
        assert re.search(r'approved by the Product Owner[^\n]*Rule P4-02', skill(name)), name
