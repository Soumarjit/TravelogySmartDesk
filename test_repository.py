from app.repositories import CategoryRepository, RemarkRepository

categories = CategoryRepository().get_all()

print("Categories")

for category in categories:
    print(category)

print()

remarks = RemarkRepository().get_all()

print("Remarks:", len(remarks))

for remark in remarks[:5]:
    print(remark.title)
