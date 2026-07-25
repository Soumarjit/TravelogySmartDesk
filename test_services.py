from app.services import KnowledgeService

service = KnowledgeService()

print()

print("Categories")

for category in service.get_categories():
    print(category.name)

print()

print("Remarks")

for remark in service.get_all_remarks():
    print(remark.title)

print()

print("Refund category")

refund = service.get_remarks_by_category(5)

for remark in refund:
    print(remark.title)
