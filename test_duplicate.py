
from duplicate_detector import check_duplicate

result = check_duplicate(
    "There is a huge pothole on the road",
    "Pari Chowk"
)

if result:
    print("Possible Duplicate Found!")
    print("Existing Complaint ID:", result["complaint_id"])
    print("Similarity:", result["similarity"], "%")
else:
    print("No Similar Complaint Found")
