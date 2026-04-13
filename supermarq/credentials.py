from qiskit_ibm_runtime import QiskitRuntimeService
 
print(QiskitRuntimeService.saved_accounts())
QiskitRuntimeService.delete_account()
QiskitRuntimeService.save_account(
token="", # Use the 44-character API_KEY you created and saved from the IBM Quantum Platform Home dashboard
overwrite="True",
channel="ibm_cloud",

#instance="<CRN>", # Optional
)

