
from classifier import classify_document

sample = """
Patient Name: Rahul Kumar

Complete Blood Count Report

Haemoglobin: 13.5 g/dL
White Blood Cell Count: 7500 cells/cumm
Platelet Count: 250000 cells/cumm
"""

result = classify_document(sample)

print(result)
