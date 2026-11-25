"""Doubt 3's number: how many hexadecimal hashes would alarm as bare digits if a letter touching a run
did not stop it (the plan's literal "no digit right before or after"), against a rule where a letter, a
digit or _ touching stops it. Counts only, never a value. Uses the generator's own check digits (evaluation/digits.py)."""
import hashlib, re, sys
sys.path.insert(0, sys.argv[1])
from evaluation import digits
N = 200_000
RUN = re.compile(r"(?<![0-9])([0-9]{11}|[0-9]{14})(?![0-9])")
def alarms(text):
    cpf = phone = cnpj = 0
    for m in RUN.finditer(text):
        run = m.group(1)
        if len(run) == 11:
            cpf += digits.is_cpf(run); phone += digits.phone_shaped(run)
        else:
            cnpj += digits.is_cnpj(run) and not digits.is_datetime(run)
    return cpf, phone, cnpj
for name, size in (("sha256", 64), ("git sha-1", 40)):
    any_hit = c = p = n = 0
    for i in range(N):
        h = hashlib.sha256(f"{name}:{i}".encode()).hexdigest()[:size]
        a = alarms(h); c += bool(a[0]); p += bool(a[1]); n += bool(a[2]); any_hit += any(a)
    print(f"{name}, {N} digests, the plan's literal rule: with a CPF-valid run {c} ({100*c/N:.3f}%), with a phone-shaped run {p} ({100*p/N:.3f}%), "
          f"with a valid CNPJ run {n} ({100*n/N:.4f}%); any of them {any_hit} ({100*any_hit/N:.3f}%)")
    print(f"{name}, the rule where a letter touching stops a run: 0 by construction (every run inside a hash touches a letter or is the whole hash)")
