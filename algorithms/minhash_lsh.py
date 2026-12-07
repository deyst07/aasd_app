import random
from collections import defaultdict

from datasketch import MinHash
from sqlalchemy import text
from sqlalchemy.orm import Session

NUM_PERM = 128
BAND_WIDTH = 4
SEED = 42
MAX_INDEXED_PROFILES = 800

_profiles = None
_signatures = None
_index = None


def jaccard(first, second):
    union = first | second
    
    return len(first & second) / len(union) if union else 1.0


def make_signature(items):
    minhash = MinHash(num_perm=NUM_PERM, seed=SEED)
    for item in sorted(items):
        minhash.update(item.encode("utf-8"))
    
    return tuple(int(value) for value in minhash.hashvalues)


def split_bands(signature, width=BAND_WIDTH):
    
    return [
        tuple(signature[start:start + width])
        for start in range(0, len(signature), width)
    ]


def build_index(signatures):
    index = defaultdict(set)
    for developer, signature in signatures.items():
        for band_number, band in enumerate(split_bands(signature)):
            index[(band_number, band)].add(developer)
    
    return index


def prepare_index(db: Session):
    global _profiles, _signatures, _index

    if _index is not None:
        return

    rows = db.execute(text("""
        SELECT DISTINCT developer_id, category
        FROM developer_interests
        WHERE developer_id IS NOT NULL AND category IS NOT NULL
    """)).all()

    profiles = defaultdict(set)
    for developer, category in rows:
        developer = str(developer).strip()
        category = str(category).strip()
        if developer and category:
            profiles[developer].add(category)

    profiles = {
        developer: categories
        for developer, categories in profiles.items()
        if len(categories) >= 2
    }
    _profiles = profiles

    names = sorted(profiles)
    if len(names) > MAX_INDEXED_PROFILES:
        names = random.Random(SEED).sample(names, MAX_INDEXED_PROFILES)

    _signatures = {
        developer: make_signature(profiles[developer])
        for developer in names
    }
    _index = build_index(_signatures)


def find_similar(db: Session, developer, limit=20):
    prepare_index(db)

    if developer not in _profiles:
        return None

    signature = _signatures.get(developer)
    if signature is None:
        signature = make_signature(_profiles[developer])

    candidates = set()
    for band_number, band in enumerate(split_bands(signature)):
        candidates.update(_index.get((band_number, band), set()))
    candidates.discard(developer)

    results = []
    for candidate in candidates:
        score = jaccard(_profiles[developer], _profiles[candidate])
        results.append({
            "developer": candidate,
            "similarity": score,
            "categories": sorted(_profiles[candidate]),
            "common_categories": sorted(_profiles[developer] & _profiles[candidate]),
        })

    results.sort(key=lambda item: (item["similarity"], item["developer"]), reverse=True)
    
    return {
        "developer": developer,
        "categories": sorted(_profiles[developer]),
        "results": results[:limit],
        "candidate_count": len(candidates),
        "profile_count": len(_profiles),
        "indexed_count": len(_signatures),
    }


def find_developer_names(db: Session, fragment, limit=20):
    prepare_index(db)
    fragment = fragment.casefold().strip()
    if not fragment:
        
        return []
    
    return sorted(
        (name for name in _profiles if fragment in name.casefold()),
        key=str.casefold
    )[:limit]
