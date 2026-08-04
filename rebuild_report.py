#!/usr/bin/env python3
"""
rebuild_report.py
Rebuilds the Redeem Event Report HTML to use per-event UUIDs for REWARD_DETAILS mapping.
This fixes the collision bug where multiple events sharing the same slug_rs_re_limit key
were getting each other's reward details.
"""
import re, json
from collections import defaultdict, OrderedDict

INPUT_HTML  = '/sessions/gifted-gracious-knuth/mnt/outputs/redeem-event-report-june2026.html'
OUTPUT_HTML = '/sessions/gifted-gracious-knuth/mnt/outputs/redeem-event-report-june2026.html'

# ── UUID list (one per DATA entry, in HTML order, non-TR servers only) ──────
# Batch 0-24  (cabalm entries 0-24)
B0 = ["0196ec0b-cd19-7039-af78-999f53aecdf0","0196ec0b-cd19-7273-a08f-6782eb04034c","2e286c63-c801-40a2-aefa-6b66a4f5dd74","2f091104-a849-5e4e-e8ef-63e270240092","2f091105-a6bf-5255-f158-671f755e5f61","31627738-1aa1-4294-a50c-3cf5bf38d8bd","38dfe510-a56d-4193-82fe-4dffe450b8d0","47b39cf6-ca3f-43a3-a9e7-d357e62e23d4","6012d039-d72f-4149-8e1c-7e9e63f51877","69b58b60-5f2b-49ef-8f09-f9211c972c5c","69f719bb-bf94-4f5b-a8d2-41377d9fc0a0","77ffcf34-4687-4373-8593-dd22557c382e","7e2772ef-bd26-46d1-bb06-165224e656a4","844b4cdb-945c-4550-a1af-63fe4f832231","99f3fcf5-2544-46d4-b159-5a7b8cd157f6","9cdd56c8-59ca-4c6c-b97d-792bf33849fa","9d3fb76f-150e-4e4e-9a7a-49dca2c68adb","9d3fb83d-c948-4df7-bc79-a9f9afaa6eff","a1a887ca-740b-4573-a28c-4d5106e275e1","a1c0a541-1b35-4895-a937-aef160dec0cb","a1e080de-6432-42a9-8b27-50dddf046008","a1e0f265-b342-4b31-babb-1193a9c67eac","a1e26d60-0832-4bda-a504-90e7ed0f47f3","a1e28d64-f70b-456d-b654-f5e2087caac5","a1e2ad8c-0b99-414c-bc9a-9ef419961b2d"]
# Batch 25-49 (cabalm entries 25-45, cabalmsea entries 46-49)
B1 = ["a1e2c680-fc4f-4f5a-bdde-9282f7fc0cb8","a1e2c7e7-8d04-4834-b651-0b7feec7a5d6","a1ecb803-3d05-4bf1-add0-bc05d82da6d1","a1ecb963-d5bd-47bf-a68d-a63ea212115a","a1ecb9b2-c839-49f2-8937-0efb9931982c","a1f0d0ca-c006-402b-a8e5-cf60828b17ca","a1f0d8a0-cf00-4186-a72d-8ad30bb06557","a1f0dcb9-b0ee-4504-b991-f1c5b2e684dc","a1fb654c-c342-4002-9fcf-adbb53e0b1b7","a1fb7687-be8e-41a7-9259-6e4a521c63ce","a1fee872-708a-434f-88a6-ff92f4284295","a20ce7b8-9668-4b40-bc65-a52b50485aad","a217036e-843f-47bc-bc61-73d97069bb44","a2190bf6-0e87-449b-b0d2-ffe47c7604c6","bdea6ddb-2216-46d9-b4f2-32551fc45994","c5716190-5888-4b6f-97ff-4ce93364e6e7","c64acf04-467b-464b-b4f2-86297a3d20fb","e1443101-1b13-4183-abb5-02ef68b89473","f7ccf90a-3a6e-4c4f-ac95-d12bd0983942","f7ccf90a-3a6e-4c4f-ac95-d12bd0983943","f932d3fa-a2e9-403a-aad9-ba16af976704","9cdd56c8-59ca-4c6c-b97d-792bf33849fb","9f306422-dae9-4630-a468-b0fbc5c3386e","a09ad750-f996-47b4-9b2c-d6cd2dfd9456","a09ad750-f996-47b4-9b2c-d6cd2dfd9456"]
# Batch 50-74 (cabalmsea + cabalpc start)
B2 = ["a09ad750-ff3d-443f-9a03-9efba8a3f9e1","a1cee913-f1af-405b-9366-18446edd9c70","a1d0c9b7-7a82-402a-9e08-32e151e36075","a1ded7e9-b66a-414a-8cfa-33697321f11f","a1e26be4-cf0f-4360-89fa-be5e7a386ee0","a1e2ad3d-7cfd-419e-8fb2-fef4ea828690","a1e2b463-c4ae-47a9-8586-66d65c1398f3","a1e2b540-8ef7-4c12-a057-6ccf0d2818f2","a1e2b56e-68f4-44a1-95ba-0f3d95fb2dac","a1e2b71b-5540-4243-862c-b7d7d84a7e9f","a1ecb934-5c66-4a57-a7f8-c57ce3315f0e","a1ecce6e-4d5d-48d2-aec8-00e72df9ec1c","a1eccee6-423d-4552-9f7e-7c0a02f1b4b8","a1f08898-9a1a-4ca9-bb1b-df41777ce05b","a1f8d967-1679-4d0d-8380-ebfde2c8373c","a1fad468-782b-46e4-951c-b54969f30e18","a20b1605-84a9-4575-b7e2-ba04cc66e608","a20b1966-b2ed-4f3a-b80c-8ee6d9db5979","a20b2285-daea-4234-8ebd-b2752ca068cd","a20cc575-10aa-456f-8031-4917736101e9","a20ccd06-ff96-40d3-964a-21aaf4f15d98","a20ccdf7-97c5-410a-aeec-a65b7f89c45c","a21ab3d2-62ea-443f-917b-de8e8dd08b76","a21ab7d3-ff9c-4ee1-8907-674dc3fafab8","0e3c8cef-1ee0-4a41-9d39-e90a69de79b0"]
# Batch 75-99 (cabalpc)
B3 = ["102d2e0f-938b-46d6-be23-39d8af09f3a5","12418d53-001e-4cdd-81cb-4c349da066c4","1701c357-0c9a-4135-b22f-252acfaae453","4345d167-dc19-477c-aa66-eb0002f571e7","4bc938bb-c54d-46c7-b231-4587c1d25ae5","53c966c9-ef2d-596a-b60a-f7841462871a","53c966ca-ba01-5528-a6d5-cbcb1ee9f024","58daa15e-44b9-4383-9a09-9e53083ed8a9","58daa15e-44b9-4383-9a09-9e53083ed8b9","76455e73-9574-4d88-83a9-2b114c00ff94","7ff1f863-412d-43e1-8a75-4454c2ac8e8f","86899b00-b2c5-4f5e-abe7-41d99ba28721","90d21d12-1852-4c46-963c-91e5c5f3832b","92e34b16-a797-4f63-8ea3-8509fa736384","9cdd56c8-59ca-4c6c-b97d-792bf33849fc","a1a8904a-0199-433d-87b6-312d05d77bd4","a1d2525d-dcc7-41f7-a7ab-6049dfea219f","a1e28080-035e-41c9-918c-66169fd53bad","a1e28155-cc86-44f1-9cd5-0bd31a411659","a1e28efe-b3bd-424c-999e-222661f5201e","a1e2b174-1765-49b2-8954-6bd8fc32f29a","a1e2db53-bf7b-4e39-823b-53d3b8285a2c","a1e470cb-c4d9-46c1-b910-27cd83389001","a1ecbde0-f207-44b5-857c-7156bcd9a8f1","a1ecdb9a-5616-485f-aeed-50972cbec636"]
# Batch 100-124 (cabalpc end + cabalpcsea start)
B4 = ["a1ecdc10-ac41-4418-b5c2-02605b5ae717","a1f084e8-9a1e-4913-9e26-a162f9b7c25c","a1f0882f-ad22-459d-befc-f569b9d7b379","a1f0dd40-a2e1-48c1-a359-674333d2b48c","a1fef3fd-c9e6-4175-87ac-d6bec9fc1ea6","a1ff24b0-1796-4c79-bc79-a1403d3c1f33","a200db16-ae18-4526-9500-f12784f2b303","a216f84a-60d3-478a-8e6a-20b960ed56a7","a219091f-aa15-4bbe-96c7-32c2ab059696","add5360b-9a07-49cf-afd5-20be152b4f08","b79c7c22-bd0d-4471-b802-abff495edc56","c28265ea-0f45-4080-9077-dfb2d174d443","cc80aaa5-3535-4619-b3ac-8a73c6c93c38","d6d3f72b-0c91-4ceb-b481-281369655adc","f15f8a26-161b-4bd1-8b54-95f7c591612e","fa32749c-b721-4010-92f7-acbf4ae97a29","fe55d37f-6cd5-47b3-987f-e4eb6412aa0f","9cdd56c8-59ca-4c6c-b97d-792bf33849fd","a09ad7cf-15d3-4104-8d41-b10f995e83f4","a09ad7cf-1f25-4073-ae0d-bb36546686e4","a1d07537-0edf-4cef-b67c-ee6f5cb75692","a1dca451-62ae-4839-895b-630ffa7022ed","a1e27037-53c9-4b59-a01e-f7d70824c9ec","a1e2b82f-3ba0-4bb1-9036-c28eca403440","a1e2cd9c-47b2-41ce-9a8f-c53bf208f0f6"]
# Batch 125-140 (cabalpcsea end)
B5 = ["a1e47702-e61c-4df5-a2bf-77a7d1c44a18","a1ecba83-48bb-4256-98eb-8ffc0280f222","a1ece553-6bec-4071-a0c2-1f8ff7a75b15","a1ece5bc-70b6-46de-b346-bc27a7c772a1","a1f07d5e-471c-4eaa-a3c5-975753dc44fe","a1f89e80-a56f-4453-a949-99f2cd3d4229","a1fab001-f219-4fd1-bd1c-b31f99ec6f65","a1fb0387-63dd-4282-af1c-e0f4c42e2c50","a208b6f9-b59f-40be-91af-5d2e9c1ce154","a208b8dc-624e-4dd4-86ee-c4e6a83fd3e0","a208c2b8-7f1b-4eef-8808-149b358287ba","a20b2454-e3b1-4c90-9159-b2eb327abe51","a20cc65d-3068-48f9-83ec-b7c414cc7610","a20ccf13-4bb5-426f-8a97-62588f3692bd","a219c217-db7c-4471-9b1e-2ee7809af134","a21ab3c2-e885-4e11-a5ca-049a743c26b8"]

UUIDS = B0 + B1 + B2 + B3 + B4 + B5  # 141 UUIDs total

SRV_SLUG = {
    "Mobile TH":  "cabalm",
    "Mobile SEA": "cabalmsea",
    "PC TH":      "cabalpc",
    "PC SEA":     "cabalpcsea",
}

# ── Read HTML ────────────────────────────────────────────────────────────────
with open(INPUT_HTML, 'r', encoding='utf-8') as f:
    html = f.read()

print(f"HTML size: {len(html):,} bytes")

# ── Extract old REWARD_DETAILS (JSON object) ─────────────────────────────────
rd_marker = 'const REWARD_DETAILS = '
rd_start = html.find(rd_marker)
if rd_start == -1:
    raise ValueError("REWARD_DETAILS not found in HTML")
rd_obj_start = rd_start + len(rd_marker)
depth = 0
pos = rd_obj_start
while pos < len(html):
    c = html[pos]
    if c == '{': depth += 1
    elif c == '}':
        depth -= 1
        if depth == 0:
            break
    pos += 1
rd_text = html[rd_obj_start:pos+1]
old_rd = json.loads(rd_text)
print(f"Loaded old REWARD_DETAILS: {len(old_rd)} keys")

# ── Extract DATA entries from HTML ──────────────────────────────────────────
# Find DATA section
data_marker = 'const DATA = ['
data_start = html.find(data_marker) + len(data_marker)
depth = 1
pos = data_start
while pos < len(html) and depth > 0:
    c = html[pos]
    if c == '[': depth += 1
    elif c == ']': depth -= 1
    pos += 1
data_section = html[data_start:pos-1]

# Parse individual lines (each entry is on its own line)
# Format: {server:"...",name:"...",...} with optional trailing comma
entry_pattern = re.compile(
    r'\{server:"([^"]+)",name:"([^"]+)",count:\d+,limit:(\d+),enabled:\d+,rs:"([^"]+)",re:"([^"]+)"[^}]*\}'
)
data_entries = entry_pattern.findall(data_section)
# data_entries = list of (server, name, limit, rs, re_date)
print(f"Found {len(data_entries)} DATA entries")

# ── Build old_key → [uuid, ...] mapping (position-based) ────────────────────
uuid_iter = iter(UUIDS)
group_uuids = defaultdict(list)   # old_key -> ordered list of UUIDs
entry_uuid_map = []               # parallel to data_entries: (entry, uuid|None)

for (server, name, limit, rs, re_date) in data_entries:
    slug = SRV_SLUG.get(server)
    if slug:
        uuid = next(uuid_iter)
        old_key = f"{slug}_{rs}_{re_date}_{limit}"
        group_uuids[old_key].append(uuid)
        entry_uuid_map.append((server, name, limit, rs, re_date, uuid))
    else:
        entry_uuid_map.append((server, name, limit, rs, re_date, None))

# Verify UUID count
used = sum(1 for e in entry_uuid_map if e[5])
print(f"Assigned {used} UUIDs to non-TR entries (expected 141)")
assert used == 141, f"UUID count mismatch: {used}"

# ── Build new UUID-keyed REWARD_DETAILS ──────────────────────────────────────
new_rd = {}
for old_key, uuids in group_uuids.items():
    groups = old_rd.get(old_key, [])
    if not groups:
        continue
    for i, uuid in enumerate(uuids):
        if i < len(groups):
            new_rd[uuid] = groups[i]
        # If more DATA entries than REWARD_DETAILS groups, skip (no reward data)

print(f"Built new REWARD_DETAILS: {len(new_rd)} UUID-keyed entries")
print(f"  (old had {len(old_rd)} keys, {sum(len(v) for v in old_rd.values())} total groups)")

# Sanity check: เล่นมาสองปี should have ตีใกล้ + ตีไกล rewards
uuid_playsince = "a217036e-843f-47bc-bc61-73d97069bb44"
if uuid_playsince in new_rd:
    r_names = [r['name'] for r in new_rd[uuid_playsince].get('rewards', [])]
    print(f"  ✓ เล่นมาสองปี rewards: {r_names}")
else:
    print(f"  ✗ WARNING: เล่นมาสองปี UUID not in new_rd")

uuid_franky = "a2190bf6-0e87-449b-b0d2-ffe47c7604c6"
if uuid_franky in new_rd:
    r_names = [r['name'] for r in new_rd[uuid_franky].get('rewards', [])]
    print(f"  ✓ Franky Football rewards: {r_names}")
else:
    print(f"  ✗ WARNING: Franky UUID not in new_rd")

# ── Patch 1: Add event_id to each DATA entry line ───────────────────────────
# Strategy: process line by line, track entry index
lines = html.split('\n')
new_lines = []
uuid_idx = 0  # index into entry_uuid_map

# Find DATA section line range
in_data = False
data_entry_re = re.compile(r'^  \{server:"')
end_data_re = re.compile(r'^\];')

# We'll iterate and inject event_id before the closing }
entry_idx = 0
for line in lines:
    # Detect start/end of DATA
    if 'const DATA = [' in line:
        in_data = True
        new_lines.append(line)
        continue
    if in_data and line.strip() == '];':
        in_data = False
        new_lines.append(line)
        continue
    if in_data and data_entry_re.match(line):
        # This is a DATA entry line — inject event_id
        if entry_idx < len(entry_uuid_map):
            uuid = entry_uuid_map[entry_idx][5]
            entry_idx += 1
            uuid_str = f'"{uuid}"' if uuid else 'null'
            # Insert before closing } (handle optional trailing comma)
            trailing = ''
            stripped = line.rstrip()
            if stripped.endswith(','):
                stripped = stripped[:-1]
                trailing = ','
            # stripped ends with }
            assert stripped.endswith('}'), f"Unexpected line format: {line!r}"
            line = stripped[:-1] + f',event_id:{uuid_str}' + '}' + trailing
    new_lines.append(line)

html = '\n'.join(new_lines)
print(f"Patched {entry_idx} DATA entry lines with event_id")

# ── Patch 2: Replace old REWARD_DETAILS with new UUID-keyed version ──────────
new_rd_json = json.dumps(new_rd, ensure_ascii=False)
old_rd_block = html[html.find('const REWARD_DETAILS = '):html.find('const REWARD_DETAILS = ') + len('const REWARD_DETAILS = ') + len(rd_text)]
new_rd_block = f'const REWARD_DETAILS = {new_rd_json}'
html = html.replace(f'const REWARD_DETAILS = {rd_text}', f'const REWARD_DETAILS = {new_rd_json}', 1)
print(f"Replaced REWARD_DETAILS ({len(rd_text):,} → {len(new_rd_json):,} chars)")

# ── Patch 3: Update makeRow to use r.event_id instead of slug+date key ───────
# Find and replace the key construction in makeRow / toggleSub
old_key_js = "const key = SRV_SLUG[r.server]+'_'+r.rs+'_'+r.re+'_'+r.limit;"
new_key_js = "// event_id-based lookup (collision-safe)"
old_groups_js = "const groups = (REWARD_DETAILS[key]||[]);"
new_groups_js = "const groups = r.event_id && REWARD_DETAILS[r.event_id] ? [REWARD_DETAILS[r.event_id]] : [];"

if old_key_js in html:
    html = html.replace(old_key_js, new_key_js, 1)
    html = html.replace(old_groups_js, new_groups_js, 1)
    print("✓ Updated makeRow key lookup to use r.event_id")
else:
    print("✗ WARNING: Could not find makeRow key lookup — searching for alternative pattern")
    # Try to find the groups line directly
    if old_groups_js in html:
        html = html.replace(old_groups_js, new_groups_js, 1)
        print("  ✓ Found and replaced groups lookup directly")
    else:
        print("  ✗ Could not update groups lookup — manual inspection needed")
        # Print context around REWARD_DETAILS usage in JS
        idx = html.find('REWARD_DETAILS[')
        if idx > -1:
            print("  Context:", html[idx-100:idx+200])

# ── Write output ─────────────────────────────────────────────────────────────
with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"\nDone! Output: {OUTPUT_HTML}")
print(f"  File size: {len(html):,} bytes")
