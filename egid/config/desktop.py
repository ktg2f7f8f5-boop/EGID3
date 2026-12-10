from frappe import _

def get_data():
    return [
        {"module_name":"Investor Management","type":"module","label":_("Investor Management"),"color":"blue","icon":"octicon octicon-organization"},
        {"module_name":"Industrial Marketplace","type":"module","label":_("Industrial Marketplace"),"color":"orange","icon":"octicon octicon-home"},
        {"module_name":"Investor Journey","type":"module","label":_("Investor Journey"),"color":"green","icon":"octicon octicon-workflow"},
        {"module_name":"Brokerage","type":"module","label":_("Brokerage"),"color":"purple","icon":"octicon octicon-briefcase"},
        {"module_name":"Professional Services","type":"module","label":_("Professional Services"),"color":"cyan","icon":"octicon octicon-tools"},
    ]
