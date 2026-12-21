def prompt_shipment_from_cli():
    shipment_data={}
    shipment_data["length"]=float(input("length (cm):"))
    shipment_data["width"]=float(input("Width (cm):"))
    shipment_data["height"]=float(input("Height (cm):"))
    shipment_data["actual_weight"]=float(input("Actual weight (kg):"))
    shipment_data["product_cost"]=float(input("Product cost:"))
    shipment_data["selling_price"]=float(input("Selling price:"))

    payment=input("payment method(cod or prepaid):").lower()
    while payment!= "cod" and payment!= "prepaid":
        print("please enter either cod or prepaid")
        payment=input("payment method(cod or prepaid):")
    shipment_data["payment_method"]=payment
    shipment_data["destination"]=input("destination city:")
    return shipment_data


def validate_shipment_input(shipment_data):
    errors=[]
    data=["length","width","height","actual_weight","product_cost","selling_price"]
    for item in data:
        if item not in shipment_data:
            errors.append(item+"is missing")
        elif shipment_data[item]<=0:
            errors.append(item+"must be positive")

    if "payment_method" not in shipment_data:
        errors.append("payment_method is missing")
    elif shipment_data["payment_method"]!="cod" and shipment_data["payment_method"]!="prepaid":
        errors.append("payment_method is invalid")

    if "destination" not in shipment_data:
        errors.append("destination is missing")
    elif shipment_data["destination"]=="":
        errors.append("destination is invalid")

    if len(errors)==0:
        is_valid= True
    else:
        is_valid=False
    return is_valid,errors


def load_data_from_file(file_path):
    data=[]
    file=open(file_path,"r")
    for line in file:
        line=line.strip()
        parts=line.split(",")
        data.append(parts)
    file.close()
    return data



def build_comparison_report(shipment,offers,recommended):
    report_text="shipping report\n"
    report_text=report_text+"length:"+str(shipment["length"])+"\n"
    report_text=report_text+"width:"+str(shipment["width"])+"\n"
    report_text=report_text+"height:"+str(shipment["height"])+"\n"
    report_text=report_text+"actual_weight:"+str(shipment["actual_weight"])+"\n"
    report_text=report_text+"product_cost:"+str(shipment["product_cost"])+"\n"
    report_text=report_text+"selling_price:"+str(shipment["selling_price"])+"\n"
    report_text=report_text+"destination:"+shipment["destination"]+"\n"
    report_text=report_text+"payment method:"+shipment["payment_method"]+"\n"

    report_text=report_text+"\nAll offers:\n"
    for offer in offers:
       report_text=report_text+(offer["carrier_name"])+"-cost:"+str(offer["cost"])+"-days:"+str(offer["days"])+"\n"

    report_text=report_text+"\nRecommended carrier:"+recommended["carrier_name"]+"\n"
    profit=shipment["selling_price"]-shipment["product_cost"]-recommended["cost"]
    report_text=report_text+"expected profit:"+str(profit)+"\n"
    return report_text


def save_report_to_file(report_text,output_path):
    file = open(output_path,'w')
    file.write(report_text)
    file.close()
    return True




