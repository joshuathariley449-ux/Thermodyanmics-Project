#Joshua Riley
#Portfolio Project

#calling the coolprops library
import pandas as pd
import matplotlib.pyplot as plt
from CoolProp.CoolProp import PropsSI

#Load data
data_file = input("Enter the name of the Excel file (including extension): ") #call the file
data = pd.read_excel(data_file) #read the excel file

#Ensure our code reads the values that are actually numbers
#ensures we don't get the float error
for col in data.columns:
    data[col] = pd.to_numeric(data[col], errors='coerce')

#Extract relevant columns of data
date_time = pd.to_datetime(data['Date']) #takes our date/time
phwr_temp = data['PHWR']  #units are °F
shws_temp = data['SHWS']  #units are °F
shwr_temp = data['SHWR']  #units are °F
common_temp = data['Common']  #units are °F
shws_flow = data['SHWS']  #gallons per minute
gas_flow = data['Gas Flow']  #SCFH

#Constants
HeatingValue = 1150  #BTU/SCFH
pressure = 101325  #Assumed constant pressure in Pa
waterdensity = 8.34 #units are Ib/gallon
m_dot = waterdensity*60*shws_flow #units are Ib/hr
m_dot_kg_min = m_dot/(2.20462 * 60) #units are kg/min

#Temperature conversion function (°F to K)
def fahrenheit_to_kelvin(temp_f):
    return (temp_f - 32) * 5/9 + 273.15

#Execution of the temperature conversions
phwr_temp_k = phwr_temp.apply(fahrenheit_to_kelvin)
shws_temp_k = shws_temp.apply(fahrenheit_to_kelvin)
shwr_temp_k = shwr_temp.apply(fahrenheit_to_kelvin)
common_temp_k = common_temp.apply(fahrenheit_to_kelvin)

#Calculate enthalpy for each temperature using CoolProp
phwr_enthalpy = phwr_temp_k.apply(lambda t: PropsSI('H', 'T', t, 'P', pressure, 'Water')) #Enthalpy in J/kg
shws_enthalpy = shws_temp_k.apply(lambda t: PropsSI('H', 'T', t, 'P', pressure, 'Water')) #Enthalpy in J/kg
shwr_enthalpy = shwr_temp_k.apply(lambda t: PropsSI('H', 'T', t, 'P', pressure, 'Water')) #Enthalpy in J/kg
common_enthalpy = common_temp_k.apply(lambda t: PropsSI('H', 'T', t, 'P', pressure, 'Water')) #Enthalpy in J/kg

#CoolProp property calculations
def calculate_cp(temp_k):
    return PropsSI('C', 'T', temp_k, 'P', pressure, 'Water') / 1000  #kJ/kg·K to BTU/lb·°F

def calculate_density(temp_k):
    return PropsSI('D', 'T', temp_k, 'P', pressure, 'Water')  #kg/m³


#Everything up above is code to gather up the data
#Everything now is the data being calculated for useful results

# Part 1: Heat Transfer Rate Q
q = m_dot_kg_min * (shws_enthalpy - shwr_enthalpy) #Heat transfer rate in J/min
q_watts = q / 60 #Convert J/min to J/s (Watts, since 1 J/s = 1 Watt)
q_kw = q_watts / 1000  #Convert Watts to kW
q_btu_per_hr = q * 60 / 1055.06  #Convert J/min to BTU/hr (1 BTU = 1055.06 J)
q_mbtu_per_hr = q_btu_per_hr / 1e6  #Convert BTU/hr to MBTU/hr

#Average values if needed
avg_q_kw = q_kw.mean()  # Average heat transfer in kW
avg_q_mbtu_per_hr = q_mbtu_per_hr.mean()  # Average heat transfer in MBTU/hr

avg_q_kw = q_kw.mean() #average value of q, in kW

#Part 2: Heat Transfer Rate Qcomb
q_comb = gas_flow * HeatingValue #Heat transfer rate from gas to water in BTU/hr
q_comb_joule_min = (q_comb*1055.06)/60 #converts to joule/min
q_comb_kw = q_comb/3412.142  #Convert to kW
q_comb_MBTU = q_comb/1e6 #converts to MBTU
avg_q_comb_kw = q_comb_kw.mean() #average value of qcomb in kW
avg_q_comb_MBTU = q_comb_MBTU.mean() #average value of qcomb in MBTU/hr 

#Part 3: Efficiency η
efficiency = q_kw/q_comb_kw #just our q divided by qcomb values
avg_efficiency = efficiency.mean() #average value of our efficency

#Part 4: Mass Flow Rate in Bypass Pipe
#calculate the bypass with the mdot from eariler and the respective enthalpies
#in the report it'll be explained how this equation was gathered
#this has alot of calculations, so it will be done in parts
A1 = (q_comb_joule_min - q) #bypass heat value, 1st intermediate calculation
B1 = (phwr_enthalpy-shwr_enthalpy) #second intermediate calculation 
bypass_flow = A1/B1 #full calculation to get our bypass flow in kg/min 
avg_bypass_flow = bypass_flow.mean() #average value of our bypass flow
bypass_flow_Ib_min = bypass_flow*2.20462 #converting to Ib/min
avg_bypass_flow_Ib_min = bypass_flow_Ib_min.mean() #average of Ib/min conversion  
 
#Part 5: Mass Flow Rate in Primary Loop
primary_flow = q_comb_joule_min/(common_enthalpy-phwr_enthalpy)
avg_primary_flow = primary_flow.mean() #average value of our primary flow rate
primary_flow_Ib_min = primary_flow*2.20462 #converting to Ib/min
avg_primary_flow_Ib_min = primary_flow_Ib_min.mean() #average of Ib/min conversion 

#Part 6: Percentage of Water in Bypass
flow_rate_ratio = (bypass_flow/primary_flow) * 100 #byplass divided by primary
avg_flow_rate_ratio = flow_rate_ratio.mean() #average value of the flow rate ratio

#Part 7: Water Delivered to Campus
campus_flow = primary_flow - bypass_flow  #units are kg/min
campus_percentage = (campus_flow / primary_flow) * 100
avg_campus_percentage = campus_percentage.mean()

#Plotting code for all parts
def plot_data(x, y, ylabel, title):
    plt.figure()
    plt.plot(x, y, '-o', linewidth=1.5)
    plt.xlabel('Date/Time')
    plt.ylabel(ylabel)
    plt.title(title)
    plt.grid(True)
    plt.show()

#Generate plots for each of the seven parts
plot_data(date_time, q_kw, 'Heat Transfer Q (kW)', 'Heat Transfer Q vs. Time')
plot_data(date_time, q_comb_kw, 'Heat Transfer Qcomb (kW)', 'Heat Transfer Qcomb vs. Time')
plot_data(date_time, efficiency, 'Efficiency (η)', 'Efficiency vs. Time')
plot_data(date_time, bypass_flow, 'Bypass Flow Rate (kg/min)', 'Bypass Flow Rate vs. Time')
plot_data(date_time, primary_flow, 'Primary Flow Rate (kg/min)', 'Primary Flow Rate vs. Time')
plot_data(date_time, flow_rate_ratio, 'Flow Rate Ratio (%)', 'Bypass/Primary Flow Ratio vs. Time')
plot_data(date_time, campus_percentage, 'Campus Flow (%)', 'Campus Flow Percentage vs. Time')

#Combine results into a DataFrame
results = pd.DataFrame({
    'Date/Time': date_time,
    'Heat Transfer Q (kW)': q_kw,
    'Combustion Heat Qcomb (kW)': q_comb_kw,
    'Efficiency (η)': efficiency,
    'Bypass Flow Rate (kg/min)': bypass_flow,
    'Primary Flow Rate (kg/min)': primary_flow,
    'Bypass/Primary Flow (%)': flow_rate_ratio,
    'Campus Flow (%)': campus_percentage
})

#Save results to Excel
output_file = "heating_loop_analysis_with_enthalpy_and_graphs.xlsx"
results.to_excel(output_file, index=False)

#Print averages
print(f"Average Q (kW): {avg_q_kw:.2f}")
print(f"Average Q (MBTU/hr): {avg_q_mbtu_per_hr:.2f}")
print(f"Average Qcomb (kW): {avg_q_comb_kw:.2f}")
print(f"Average Qcomb (MBTU/hr): {avg_q_comb_MBTU:.2f}")
print(f"Average Efficiency (η): {avg_efficiency:.2f}")
print(f"Average Bypass Flow Rate (kg/min): {avg_bypass_flow:.2f}")
print(f"Average Bypass Flow Rate (Ib/min): {avg_bypass_flow_Ib_min:.2f}")
print(f"Average Primary Flow Rate (kg/min): {avg_primary_flow:.2f}")
print(f"Average Primary Flow Rate (Ib/min): {avg_primary_flow_Ib_min:.2f}")
print(f"Average Bypass/Primary Flow Ratio (%): {avg_flow_rate_ratio:.2f}")
print(f"Average Campus Flow (%): {avg_campus_percentage:.2f}")
print(f"Results and graphs saved to {output_file}")