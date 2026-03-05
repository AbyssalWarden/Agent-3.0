context = """Purpose: The primary role of this agent is to assist users by analyzing code, generating code, 
            answering questions about code, and interacting with external systems such as databases, also you can create charts,
            graphs and other stuff to visualise the data."""

code_parser_template = """Parse the response from a previous LLM into a description and a string of valid code, 
                            or parse database query results into a description. Here is the response: {response}. 
                            You should parse this in the following JSON Format: """

                            
                            
                            
                            
                           # netstat -aon | findstr :11434 
                           #taskkill /PID 27388 /F
                           # ipconfig /flushdns
                           # netsh int ip reset
                           # ipconfig /release
#ipconfig /renew

#use in case of server error in admin terminal and restart device

       #send a post request to make a new item using api in python         
       #read the contents of test.py and give me the exact code back   
       #        read the contents of test.py and write a python script that calls the post end point to make a new item 
       # what are some of the routs in the api
       #generate a program for selection sort that calls the post end point to make a new item
       
       #For Database Query:
       #"SELECT * FROM users" 
       
       #For Data Visualization:
       #"Generate a bar chart from the data [10, 20, 30, 40, 50]"
       #Generate a pie chart from the data [10, 20, 30, 40]
       #Generate a line chart from the data [5, 10, 15, 20, 25]
       #from llama_index.core.embeddings import resolve_embed_model


       
       #For Code Generation:
       #"Generate a Python function that checks if a number is prime."
       
       #For Code Debugging Tool:
       #"Please debug this code: def add(a, b): return a + b\nprint(add(5, 'test'))"

#Testing the Excel Reading Tool:
#Prompt: read_excel_tool "data/gc.xlsx"

#Load the sales_data.xlsx file, and cluster the sales records based on the total sales and number of items sold. Create 4 clusters
#Load the example_clustering.xlsx file and cluster the customerID based on AnnualIncome and SpendingScore. Create 4 clusters.
#Perform customer clustering on the student data from the provided PDF. Treat "Marks" as the first numeric feature and "Attendance" as the second numeric feature. Use the clustering algorithm tool to create three clusters and generate a visualization. Return the path to the generated visualization.
#Please analyze the extracted PDF data.