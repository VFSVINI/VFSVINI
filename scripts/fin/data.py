"""Coleta de dados reais do GitHub para os paineis (GraphQL + REST). Sem nada inventado.

Uso: dados = carregar(); em desenvolvimento, o resultado pode ser guardado em cache (JSON).
"""
import base64
import json
import os
import re
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

USER = os.environ.get("GITHUB_USER", "VFSVINI")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
CONFIG = Path(__file__).resolve().parents[2] / "profile.config.json"


def _req(url, data=None):
    h = {"Authorization": f"bearer {TOKEN}", "User-Agent": "profile-fin", "Accept": "application/vnd.github+json"}
    return urllib.request.Request(url, data=data, headers=h)


def gql(query, **variables):
    r = _req("https://api.github.com/graphql", json.dumps({"query": query, "variables": variables}).encode())
    with urllib.request.urlopen(r, timeout=60) as f:
        d = json.load(f)
    if "errors" in d:
        raise SystemExit(f"GraphQL: {d['errors']}")
    return d["data"]


def rest(path, tries=6):
    """GET REST com nova tentativa: /stats/* responde 202 enquanto o GitHub calcula."""
    for _ in range(tries):
        try:
            with urllib.request.urlopen(_req(f"https://api.github.com{path}"), timeout=60) as f:
                if f.status == 200:
                    return json.load(f)
        except Exception:
            pass
        time.sleep(2)
    return None


REPO = """name description pushedAt createdAt isPrivate isArchived url stargazerCount
 primaryLanguage{name color}
 languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}
 repositoryTopics(first:12){nodes{topic{name}}}"""

Q_BASE = """query($u:String!){user(login:$u){name login createdAt
 pinnedItems(first:6,types:REPOSITORY){nodes{... on Repository{""" + REPO + """}}}
 repositories(ownerAffiliations:OWNER,isFork:false,first:60,orderBy:{field:PUSHED_AT,direction:DESC}){nodes{""" + REPO + """}}
 contributionsCollection{
  contributionCalendar{weeks{contributionDays{date contributionCount}}}
  pullRequestContributions(first:100){nodes{occurredAt}}
  pullRequestReviewContributions(first:100){nodes{occurredAt}}
  issueContributions(first:100){nodes{occurredAt}}}}}"""

TOT = "totalCommitContributions totalPullRequestContributions totalPullRequestReviewContributions totalIssueContributions"


def periodos(now):
    """Totais por periodo (365/90/30 dias) e o periodo anterior equivalente."""
    out, parts, vars_ = {}, [], {}
    decl = []
    for d in (365, 90, 30):
        for k, (a, b) in {"atual": (now - timedelta(days=d), now), "anterior": (now - timedelta(days=2 * d), now - timedelta(days=d))}.items():
            key = f"p{d}{'a' if k == 'atual' else 'n'}"
            decl += [f"${key}f:DateTime!", f"${key}t:DateTime!"]
            vars_[f"{key}f"], vars_[f"{key}t"] = a.isoformat(), b.isoformat()
            parts.append(f"{key}:contributionsCollection(from:${key}f,to:${key}t){{{TOT}}}")
    q = f"query($u:String!,{','.join(decl)}){{user(login:$u){{{' '.join(parts)}}}}}"
    r = gql(q, u=USER, **vars_)["user"]
    for d in (365, 90, 30):
        def pick(x):
            return {"commits": x["totalCommitContributions"], "prs": x["totalPullRequestContributions"],
                    "reviews": x["totalPullRequestReviewContributions"], "issues": x["totalIssueContributions"]}
        out[d] = {"atual": pick(r[f"p{d}a"]), "anterior": pick(r[f"p{d}n"])}
    return out


def semanal(datas, now, semanas=52):
    """Conta ocorrencias por semana (a mais recente por ultimo)."""
    v = [0] * semanas
    for s in datas:
        t = datetime.fromisoformat(s.replace("Z", "+00:00"))
        i = semanas - 1 - int((now - t).days // 7)
        if 0 <= i < semanas:
            v[i] += 1
    return v


HUMAN = {
    "domainOnlyDependsOnJava": "O domínio só depende de Java puro",
    "domainIsPure": "O domínio só depende de Java puro",
    "domainDependsOnlyOnTheJdk": "O domínio só depende do JDK",
    "applicationDependsOnlyOnDomainAndJdk": "A aplicação só enxerga o domínio",
    "monteCarloIsPureDomain": "O Monte Carlo vive no domínio puro",
    "applicationOnlyDependsOnDomain": "A aplicação só enxerga o domínio",
    "applicationDependsOnlyOnDomain": "A aplicação só enxerga o domínio",
    "webDoesNotTouchInfrastructure": "A web não enxerga a infraestrutura",
    "infrastructureDoesNotTouchWeb": "A infraestrutura não enxerga a web",
    "noSimulatorInProduction": "Nenhum simulador em produção",
    "randomnessOnlyForRetryJitter": "Aleatoriedade só para jitter de retry",
    "seededRandomnessOnlyForRetryJitterAndMonteCarlo": "Semente fixa só em retry e Monte Carlo",
}


def humanize(name):
    s = re.sub(r"(?<!^)(?=[A-Z])", " ", name).lower()
    return s[:1].upper() + s[1:]


def arquitetura(repo):
    """Detecta Clean Architecture pela arvore do repositorio (domain/application/infrastructure) e le as regras do ArchUnit."""
    tree = rest(f"/repos/{USER}/{repo}/git/trees/HEAD?recursive=1")
    if not tree:
        return None
    paths = [t["path"] for t in tree["tree"]]
    dirs = {}
    for p in paths:
        m = re.match(r"(.*/)?(domain|application|infrastructure|web|adapters?|ports?)/([^/]+)(/|$)", p)
        if m:
            pre = m.group(1) or ""
            if "/test/" in p or p.startswith("src/test"):
                continue
            dirs.setdefault(m.group(2), set()).add(m.group(3) if "." not in m.group(3) else None)
    if not {"domain", "application", "infrastructure"} <= dirs.keys():
        return None
    mods = {k: sorted(x for x in v if x) for k, v in dirs.items()}
    rules = []
    for p in paths:
        if re.search(r"(Architecture|ArchTest|ModuleBoundar).*\.java$", p):
            f = rest(f"/repos/{USER}/{repo}/contents/{p}", tries=2)
            if f and f.get("content"):
                src = base64.b64decode(f["content"]).decode("utf-8", "replace")
                for m in re.finditer(r"@ArchTest\s+(?:static\s+final\s+ArchRule\s+(\w+)|(?:public\s+)?(?:static\s+)?void\s+(\w+))", src):
                    nome = m.group(1) or m.group(2)
                    rules.append((nome, HUMAN.get(nome) or humanize(nome)))
    runs = rest(f"/repos/{USER}/{repo}/actions/runs?per_page=20&status=completed", tries=2) or {}
    ci = next((r_["conclusion"] for r_ in runs.get("workflow_runs", []) if r_["conclusion"] in ("success", "failure")), None)
    tests = sum(1 for p in paths if p.endswith("Test.java") or p.endswith("Tests.java"))
    adrs = sum(1 for p in paths if re.search(r"(^|/)(docs/)?adr/\d+", p))
    return {"repo": repo, "modulos": mods, "regras": rules, "testes": tests, "adrs": adrs, "ci": ci}


def carregar(cache=None):
    if cache and Path(cache).exists():
        return json.loads(Path(cache).read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc)
    cfg = json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {}
    ocultar = {x.lower() for x in cfg.get("ocultar", [])}
    u = gql(Q_BASE, u=USER)["user"]
    cc = u["contributionsCollection"]
    dias = [(d["date"], d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    repos = [r for r in u["repositories"]["nodes"] if not r["isArchived"] and r["name"].lower() not in ocultar and r["name"] != USER]
    pins = [r for r in u["pinnedItems"]["nodes"] if r and r["name"].lower() not in ocultar and r["name"] != USER]
    limite = now - timedelta(days=365)
    ativos = [r for r in repos if datetime.fromisoformat(r["pushedAt"].replace("Z", "+00:00")) >= limite]
    nomes = {r["name"] for r in ativos} | {r["name"] for r in pins}
    part = {}
    for n in sorted(nomes):
        p = rest(f"/repos/{USER}/{n}/stats/participation")
        part[n] = (p or {}).get("owner") or [0] * 52
    top = max(nomes, key=lambda n: sum(part[n])) if nomes else None
    def codigo(n):
        r_ = next((x for x in repos + pins if x["name"] == n), None)
        return sum(e["size"] for e in r_["languages"]["edges"]) if r_ else 0
    escolhido = cfg.get("arquitetura") or max(nomes, key=codigo)
    # rodizio: o projeto principal fica fixo; outro so entra se tiver mais codigo que ele e a mesma assinatura de arquitetura
    maiores = [n for n in sorted(nomes, key=lambda n: -codigo(n)) if n != escolhido and codigo(n) > codigo(escolhido)][:2]
    arqs = [a for a in (arquitetura(n) for n in [escolhido] + maiores) if a]
    dados = {
        "agora": now.isoformat(),
        "nome": u["name"] or USER,
        "criado": u["createdAt"],
        "dias": dias,
        "periodos": {str(k): v for k, v in periodos(now).items()},
        "serie": {
            "prs": semanal([n["occurredAt"] for n in cc["pullRequestContributions"]["nodes"]], now),
            "reviews": semanal([n["occurredAt"] for n in cc["pullRequestReviewContributions"]["nodes"]], now),
            "issues": semanal([n["occurredAt"] for n in cc["issueContributions"]["nodes"]], now),
            "commits": [sum(part[n][i] for n in part) for i in range(52)],
        },
        "pins": pins,
        "repos": ativos,
        "part": part,
        "arquiteturas": arqs,
    }
    if cache:
        Path(cache).write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
    return dados


if __name__ == "__main__":
    d = carregar(os.environ.get("FIN_CACHE", "fin-cache.json"))
    print({k: (len(v) if hasattr(v, "__len__") else v) for k, v in d.items()})
    print([a["repo"] for a in d["arquiteturas"]], d["arquiteturas"][0]["ci"])
