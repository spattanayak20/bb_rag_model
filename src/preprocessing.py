import os
import tarfile
from collections import defaultdict

root_dir = '.'
data_dir = 'data'
os.makedirs(data_dir, exist_ok=True)

# Store lines grouped by filename
merged_files = defaultdict(list)

# Find all .tgz files in root
for tgz_file in os.listdir(root_dir):
    if tgz_file.endswith('.tgz'):
        with tarfile.open(os.path.join(root_dir, tgz_file), "r:gz") as tar:
            for member in tar.getmembers():
                if member.isfile():
                    f = tar.extractfile(member)
                    content = f.read().decode('utf-8')
                    merged_files[member.name].append(content)

# Merge contents and write back
for filename, contents in merged_files.items():
    target_path = os.path.join(data_dir, filename)
    with open(target_path, 'w', encoding='utf-8') as out_file:
        for content in contents:
            out_file.write(content)
            out_file.write('\n')  # Optional: add newline separator

print("Extraction and merging complete.")