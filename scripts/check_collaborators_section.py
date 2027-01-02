#!/usr/bin/env python3
"""Synthetic acceptance tests for the collaborator publication gate."""
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
from build_collaborators_section import POLICY, apply, render, validate

TODAY=date(2027,1,1)
EMPTY={"schema":1,"policy":POLICY,"language_target":181,"records":[]}
GOOD={"id":"IG-C-9999","kind":"institution","name":"TEST ONLY",
      "scope_tr":"Sentetik arşiv katkısı","scope_en":"Synthetic archive contribution",
      "confirmed_on":"2026-12-31","consent_on":"2026-12-31","valid_through":"2027-01-01",
      "contribution_confirmed":True,"public_naming_consent":True,
      "agreement_sha256":"a"*64,"consent_sha256":"b"*64,"public_url":"https://example.test/"}
def registry(*records):
    data=deepcopy(EMPTY);data["records"]=list(records);return data
def changed(**kwargs):
    return dict(GOOD,**kwargs)
def rejects(data):
    try:validate(data,TODAY)
    except (ValueError,TypeError):return
    raise AssertionError("Invalid registry was accepted")
def main():
    empty=render(EMPTY,TODAY)
    assert 'data-confirmed-count="0"' in empty and 'Henüz ilan edilmiş' in empty
    assert 'TEST ONLY' not in empty and '<form' not in empty
    ok=render(registry(GOOD),TODAY)
    assert 'data-confirmed-count="1"' in ok and 'TEST ONLY' in ok
    assert 'Synthetic archive contribution' in ok and 'Henüz ilan edilmiş' not in ok
    assert GOOD["agreement_sha256"] not in ok and GOOD["consent_sha256"] not in ok
    assert 'TEST ONLY' not in render(registry(GOOD),date(2027,1,2))
    assert 'TEST ONLY' in render(registry(changed(valid_through=None)),date(2027,1,2))
    cases=[
      registry(changed(contribution_confirmed=False)),
      registry(changed(public_naming_consent=False)),
      registry(changed(contribution_confirmed=1)),
      registry(changed(public_naming_consent="yes")),
      registry(changed(agreement_sha256="not a digest")),
      registry(changed(consent_sha256="0"*64)),
      registry(changed(confirmed_on="2027-01-02")),
      registry(changed(consent_on="2027-01-02")),
      registry(changed(valid_through="2026-12-30")),
      registry(changed(name="someone@example.test")),
      registry(changed(name="<img src=x>")),
      registry(changed(scope_en="Confidential https://example.test")),
      registry(changed(public_url="https://user:pass@example.test/")),
      registry(changed(public_url="https://example.test/?token=abc")),
      registry(changed(public_url="javascript:alert(1)")),
      registry(changed(email="not allowed")),
      registry(GOOD,changed(name="other")),
      registry(GOOD,changed(id="IG-C-9998")),
      dict(EMPTY,language_target=33)]
    for data in cases:rejects(data)
    escaped=render(registry(changed(name='Test "A" & B')),TODAY)
    assert 'Test &quot;A&quot; &amp; B' in escaped
    old='<section class="ig-doors" id="ortaklarimiz" aria-labelledby="ig-partners"><h2>Old</h2></section>'
    assert apply(old,empty)==empty and apply(empty,empty)==empty
    try:apply(old+old,empty)
    except ValueError:pass
    else:raise AssertionError("duplicate section accepted")
    print(f"Collaborator tests passed: 19 rejection cases + positive, expiry, privacy, escaping and deterministic replacement checks; no real contributor fixtures.")
if __name__=="__main__":main()
