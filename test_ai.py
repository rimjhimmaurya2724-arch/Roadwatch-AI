
from ai_model import predict_category, predict_priority

test_complaints = [
    "There is a huge pothole near my house",
    "Deep pothole causing accidents on busy road",
    "Small crack on road"
]

for complaint in test_complaints:
    category = predict_category(complaint)
    priority = predict_priority(complaint)

    print("Complaint:", complaint)
    print("Category:", category)
    print("Priority:", priority)
    print("--------------------------")
