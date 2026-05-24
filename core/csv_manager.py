import csv
import os

class CSVManager:
    def __init__(self, filepath="data/tag_list.csv"):
        self.filepath = filepath
        self.tags_db = {} 
        self.headers = ["id", "tag", "category", "subcategory", "model"]
        self.load_csv()

    def load_csv(self):
        if not os.path.exists(self.filepath):
            return
            
        with open(self.filepath, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.tags_db[row['tag']] = row

    def save_csv(self):
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, mode='w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=self.headers)
            writer.writeheader()
            
            sorted_tags = sorted(self.tags_db.values(), key=lambda x: int(x['id']))
            writer.writerows(sorted_tags)

    def get_next_id(self):
        if not self.tags_db:
            return 1
        return max([int(row['id']) for row in self.tags_db.values()]) + 1

    def add_or_update_tag(self, tag_name, category="unknown", subcategory="", model="all"):
        tag_name = tag_name.strip()
        if tag_name in self.tags_db:
            self.tags_db[tag_name]['category'] = category
            self.tags_db[tag_name]['subcategory'] = subcategory
            self.tags_db[tag_name]['model'] = model
        else:
            self.tags_db[tag_name] = {
                "id": str(self.get_next_id()),
                "tag": tag_name,
                "category": category,
                "subcategory": subcategory,
                "model": model
            }
        self.save_csv()

    def delete_tag(self, tag_name):
        tag_name = tag_name.strip()
        if tag_name in self.tags_db:
            del self.tags_db[tag_name]
            self.save_csv()

    def get_tag_info(self, tag_name):
        return self.tags_db.get(tag_name.strip())
    
    def reindex_ids(self):
        sorted_tags = sorted(self.tags_db.values(), key=lambda x: int(x.get('id', 999999)))
        
        for new_id, tag_data in enumerate(sorted_tags, start=1):
            self.tags_db[tag_data['tag']]['id'] = str(new_id)
            
        self._save_db()