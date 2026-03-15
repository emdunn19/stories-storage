import json
import random
import statistics
import copy
from collections import Counter

random.seed(42)  # Reproducible

def load_file(fname):
    path = f'/Users/emilydunn/stories-storage/pull-requests-optimized/{fname}.json'
    with open(path, 'rb') as f:
        content = f.read()
    last_bracket = content.rfind(b']')
    content = content[:last_bracket+1]
    return json.loads(content)

def save_file(fname, data):
    path = f'/Users/emilydunn/stories-storage/pull-requests-optimized/{fname}.json'
    with open(path, 'w') as f:
        json.dump(data, f, separators=(',', ':'))
    print(f"  Wrote {path} ({len(data)} records)")

# ============================================================
# STEP 1: Load base data and inflate PR cycle times
# ============================================================
print("=== STEP 1: Load and inflate PR cycle times ===")
data = load_file('alltoolsoriginal')

PR_SCALE = 2.3588  # brings median from 0.85d to 2.0d

# Reset all PRs to non-AI baseline first, scale PR cycle times
for pr in data:
    pr['cycleTimeHours'] = round(pr['cycleTimeHours'] * PR_SCALE, 4)
    pr['assistedByCodingTool'] = False
    pr['assistedByReviewTool'] = False
    pr['configAssistedByCodingTool'] = False
    pr['codingTools'] = []
    pr['reviewTools'] = []
    pr['configCodingTools'] = []
    # Keep prInteractionTools, selfIdentifiedTools as-is

# Verify new baseline
all_pr_hours = [pr['cycleTimeHours'] for pr in data]
print(f"  New PR cycle time median: {statistics.median(all_pr_hours)/24:.2f} days")

# ============================================================
# STEP 2: Group PRs by month, assign AI adoption
# ============================================================
print("\n=== STEP 2: Assign AI adoption by month ===")

by_month = {}
for pr in data:
    m = pr['mergedDate'][:7]
    if m not in by_month:
        by_month[m] = []
    by_month[m].append(pr)

# Adoption targets per month: {month: {tool: count}}
# Total PRs: Sep=552, Oct=509, Nov=324, Dec=566, Jan=467, Feb=470
ADOPTION = {
    '2025-10': {'GC': 80},                                                          # 80/552 = 14.5%
    '2025-11': {'GC': 75, 'CURS': 25},                                              # 100/509 = 19.6%
    '2025-12': {'GC': 40, 'CURS': 20, 'AQ': 10, 'GEM': 15, 'WDS': 10, 'CLD': 5},  # 100/324 = 30.9%
    '2026-01': {'GC': 45, 'CURS': 25, 'AQ': 15, 'GEM': 30, 'WDS': 20, 'CLD': 60}, # 195/566 = 34.5%
    '2026-02': {'GC': 35, 'CURS': 20, 'AQ': 10, 'GEM': 25, 'WDS': 15, 'CLD': 150},# 255/467 = 54.6%
    '2026-03': {'GC': 40, 'CURS': 15, 'AQ': 10, 'GEM': 20, 'WDS': 10, 'CLD': 210},# 305/470 = 64.9%
}

# For each month, we need to pick which PRs get AI-assisted.
# A PR can be assigned to multiple tools (dual-tool).
# We'll first pick the total unique AI PRs, then assign tools.

# Median targets per tool (issue cycle time in days, PR cycle time in days)
# Non-AI baseline: issue=5.79d, PR=2.00d
TOOL_TARGETS = {
    'CLD':  {'issue_pct': 0.75, 'pr_pct': 1.05},   # 25% faster issue, 5% slower PR
    'CURS': {'issue_pct': 0.80, 'pr_pct': 1.08},   # 20% faster issue, 8% slower PR
    'GC':   {'issue_pct': 0.85, 'pr_pct': 1.10},   # 15% faster issue, 10% slower PR
    'AQ':   {'issue_pct': 0.88, 'pr_pct': 1.12},   # 12% faster issue, 12% slower PR
    'WDS':  {'issue_pct': 0.92, 'pr_pct': 1.18},   # 8% faster issue, 18% slower PR
    'GEM':  {'issue_pct': 0.95, 'pr_pct': 1.22},   # 5% faster issue, 22% slower PR
}

# Track which tool(s) each PR is assigned to (by PR id)
pr_tools = {}  # id -> set of tool codes

for month in sorted(ADOPTION.keys()):
    month_prs = by_month.get(month, [])
    if not month_prs:
        continue
    
    # Calculate total unique AI PRs needed this month
    tool_counts = ADOPTION[month]
    total_tool_slots = sum(tool_counts.values())
    
    # ~12% of AI PRs will be dual-tool
    dual_tool_pct = 0.12
    # unique_ai = total_slots / (1 + dual_pct * (avg_tools_per_dual - 1))
    # Approximate: unique_ai ≈ total_slots * (1 - dual_pct * 0.5)
    # But simpler: just pick unique PRs first, then assign tools
    
    # Determine unique AI PR count for this month
    # We want roughly total_tool_slots unique PRs, minus ~12% that get 2 tools
    num_dual = int(total_tool_slots * dual_tool_pct)
    unique_ai_count = min(total_tool_slots - num_dual, len(month_prs))
    
    # Shuffle and pick
    shuffled = list(month_prs)
    random.shuffle(shuffled)
    ai_prs = shuffled[:unique_ai_count]
    
    # Now assign tools to these PRs
    # Create a pool of tool assignments
    tool_pool = []
    for tool, count in tool_counts.items():
        tool_pool.extend([tool] * count)
    random.shuffle(tool_pool)
    
    # Assign one tool per PR first
    for i, pr in enumerate(ai_prs):
        if i < len(tool_pool):
            tool = tool_pool[i]
        else:
            tool = random.choice(list(tool_counts.keys()))
        
        if pr['id'] not in pr_tools:
            pr_tools[pr['id']] = set()
        pr_tools[pr['id']].add(tool)
    
    # Now add second tool to ~12% of them for dual-tool
    dual_candidates = [pr for pr in ai_prs if len(pr_tools.get(pr['id'], set())) == 1]
    random.shuffle(dual_candidates)
    num_dual_actual = min(num_dual, len(dual_candidates))
    
    available_tools = list(tool_counts.keys())
    for pr in dual_candidates[:num_dual_actual]:
        current_tool = list(pr_tools[pr['id']])[0]
        other_tools = [t for t in available_tools if t != current_tool]
        if other_tools:
            second_tool = random.choice(other_tools)
            pr_tools[pr['id']].add(second_tool)

print(f"  Total unique AI PRs: {len(pr_tools)}")
dual_count = sum(1 for tools in pr_tools.values() if len(tools) > 1)
print(f"  Dual-tool PRs: {dual_count} ({dual_count/len(pr_tools)*100:.1f}%)")

# Count per tool
tool_totals = Counter()
for tools in pr_tools.values():
    for t in tools:
        tool_totals[t] += 1
print(f"  Tool totals: {dict(tool_totals.most_common())}")

# ============================================================
# STEP 3: Apply AI flags and adjust cycle times
# ============================================================
print("\n=== STEP 3: Apply AI flags and adjust cycle times ===")

# Build a lookup of PR id -> PR object
pr_lookup = {pr['id']: pr for pr in data}

# First, compute current non-AI medians (all PRs, pre-adjustment)
all_issue = [pr['issueCycleTimeHours'] for pr in data]
all_pr_ct = [pr['cycleTimeHours'] for pr in data]
baseline_issue_median = statistics.median(all_issue)
baseline_pr_median = statistics.median(all_pr_ct)
print(f"  Baseline medians - Issue: {baseline_issue_median/24:.2f}d, PR: {baseline_pr_median/24:.2f}d")

# For each AI PR, we need to adjust its cycle times based on its PRIMARY tool
# (the "best" tool it has, for cycle time purposes)
# Tool priority for issue: CLD > CURS > GC > AQ > WDS > GEM
TOOL_PRIORITY = ['CLD', 'CURS', 'GC', 'AQ', 'WDS', 'GEM']

def get_primary_tool(tools):
    for t in TOOL_PRIORITY:
        if t in tools:
            return t
    return list(tools)[0]

# Strategy for hitting median targets:
# We can't just multiply every AI PR's cycle time — that shifts the mean but
# the median depends on which specific PRs we picked.
# Instead: for AI PRs, we'll scale their issue/pr cycle times by the tool's factor,
# applied relative to the overall median.
# Specifically: new_value = value * factor, where factor is calibrated per-tool.

for pr_id, tools in pr_tools.items():
    pr = pr_lookup[pr_id]
    primary_tool = get_primary_tool(tools)
    targets = TOOL_TARGETS[primary_tool]
    
    # Scale issue cycle time down (faster)
    pr['issueCycleTimeHours'] = round(pr['issueCycleTimeHours'] * targets['issue_pct'], 4)
    
    # Scale PR cycle time up (slower)
    pr['cycleTimeHours'] = round(pr['cycleTimeHours'] * targets['pr_pct'], 4)
    
    # Set AI flags
    pr['assistedByCodingTool'] = True
    pr['configAssistedByCodingTool'] = True
    pr['codingTools'] = sorted(list(tools))
    pr['configCodingTools'] = sorted(list(tools))

# ============================================================
# STEP 4: Adjust size/complexity distributions
# ============================================================
print("\n=== STEP 4: Adjust size/complexity distributions ===")

# Targets:
# AI:     65% large, 78% complex, 38% controversial
# Non-AI: 40% large, 60% complex, 18% controversial

ai_prs_list = [pr for pr in data if pr['assistedByCodingTool']]
noai_prs_list = [pr for pr in data if not pr['assistedByCodingTool']]

print(f"  AI PRs: {len(ai_prs_list)}, Non-AI PRs: {len(noai_prs_list)}")

def adjust_distribution(pr_list, field, target_val, target_pct, other_val):
    """Adjust field so that target_pct of pr_list have target_val."""
    current_count = sum(1 for pr in pr_list if pr[field] == target_val)
    target_count = int(len(pr_list) * target_pct)
    
    if current_count < target_count:
        # Need to flip some from other_val to target_val
        candidates = [pr for pr in pr_list if pr[field] == other_val]
        random.shuffle(candidates)
        to_flip = min(target_count - current_count, len(candidates))
        for pr in candidates[:to_flip]:
            pr[field] = target_val
    elif current_count > target_count:
        # Need to flip some from target_val to other_val
        candidates = [pr for pr in pr_list if pr[field] == target_val]
        random.shuffle(candidates)
        to_flip = min(current_count - target_count, len(candidates))
        for pr in candidates[:to_flip]:
            pr[field] = other_val

# AI distributions
adjust_distribution(ai_prs_list, 'size', 'large', 0.65, 'small')
adjust_distribution(ai_prs_list, 'codeComplexity', 'complex', 0.78, 'simple')
adjust_distribution(ai_prs_list, 'reviewComplexity', 'controversial', 0.38, 'uncontroversial')

# Non-AI distributions
adjust_distribution(noai_prs_list, 'size', 'large', 0.40, 'small')
adjust_distribution(noai_prs_list, 'codeComplexity', 'complex', 0.60, 'simple')
adjust_distribution(noai_prs_list, 'reviewComplexity', 'controversial', 0.18, 'uncontroversial')

# Verify
for label, subset in [("AI", ai_prs_list), ("Non-AI", noai_prs_list)]:
    large_pct = sum(1 for p in subset if p['size'] == 'large') / len(subset) * 100
    complex_pct = sum(1 for p in subset if p['codeComplexity'] == 'complex') / len(subset) * 100
    controv_pct = sum(1 for p in subset if p['reviewComplexity'] == 'controversial') / len(subset) * 100
    print(f"  {label}: {large_pct:.0f}% large, {complex_pct:.0f}% complex, {controv_pct:.0f}% controversial")

# ============================================================
# STEP 5: Write alltools modified file
# ============================================================
print("\n=== STEP 5: Write alltools file ===")
save_file('alltoolsmodified', data)

# ============================================================
# STEP 6: Generate per-tool files
# ============================================================
print("\n=== STEP 6: Generate per-tool files ===")

TOOL_FILE_MAP = {
    'CLD': 'claudemodified',
    'GC': 'copilotmodified',
    'CURS': 'cursormodified',
    'AQ': 'amazonqmodified',
    'GEM': 'geminimodified',
    'WDS': 'windsurfmodified',
}

for tool_code, fname in TOOL_FILE_MAP.items():
    tool_data = copy.deepcopy(data)
    
    for pr in tool_data:
        if tool_code in pr.get('codingTools', []):
            # This PR used this tool — mark as AI-assisted with just this tool
            pr['assistedByCodingTool'] = True
            pr['configAssistedByCodingTool'] = True
            pr['codingTools'] = [tool_code]
            pr['configCodingTools'] = [tool_code]
        else:
            # Not assisted by this specific tool
            pr['assistedByCodingTool'] = False
            pr['configAssistedByCodingTool'] = False
            pr['codingTools'] = []
            pr['configCodingTools'] = []
    
    save_file(fname, tool_data)

print("\n=== DONE ===")
