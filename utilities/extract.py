import camelot
import pandas as pd
import numpy as np
import argparse
from pypdf import PdfReader
from datetime import datetime
import os

class StatementParser:
    def __init__(self,pdf_name,bank_name='UOB',):
        self.pdf_name = pdf_name
        self.bank_name = bank_name
        if bank_name == 'UOB':
            self.bank_class = self.UOB(pdf_name)
        
    def parse_table(self,page_n):
        return self.bank_class.parser(page_n)
    def get_statement_amount(self):
        return self.bank_class.get_statement_amount()
    def classify(self,description):
        return self.bank_class.classify(description)
    def summary(self,df):
        return self.bank_class.summary(df)

    class UOB:
        def __init__(self,pdf_name):
            self.pdf_name = pdf_name
            self.col_rename = {
                    0:'Date',
                    1:'Description',
                    2:'Location',
                    3:'State',
                    4:'Amount'
                }
            self.statement_month = self.get_statement_month
        
        def get_statement_amount(self):
            statement_amount_area = camelot.read_pdf(self.pdf_name, pages='5',table_areas=['43,680,571,620'],column_tol=6,flavor='stream')[0]
            statement_amount = statement_amount_area.df.iloc[3,5].replace(',','')
            return float(statement_amount)
    
        def get_statement_month(self):
            statement_month_bb = camelot.read_pdf(self.pdf_name, pages='5',table_areas=['43,740,200,720'],flavor='stream')[0]
            return statement_month_bb.df.iloc[0,1].split(' ',1)[1]
        
        def parser(self,page_n):
            if page_n == 5 :
                tables = camelot.read_pdf(self.pdf_name, pages=str(page_n),table_areas=['43,600,571,60'],flavor='stream',row_tol=10,column_tol=5, strip_text = '\n')
                df = tables[0].df
                df = df.iloc[6:,:]
                df = df.rename(columns=self.col_rename)
                df['statement_month'] = self.statement_month
                df = df[df['Amount']!='']
                if len(df[df['State']!=''])==0:
                    df['State'] = df['Location']
                    df['Location'] = ''
                return df
            else:
                tables = camelot.read_pdf(self.pdf_name, pages=str(page_n),flavor='stream',row_tol=10,column_tol=7, strip_text = '\n')
                df = tables[0].df
                df = df.iloc[2:,:]
                df = df.rename(columns=self.col_rename)
                df['statement_month'] = self.statement_month
                df = df[df['Amount']!='']
                if len(df[df['State']!=''])==0:
                    df['State'] = df['Location']
                    df['Location'] = ''
                return df
            
        def classify(self,row):
            description = row['Description']
            amount = row['Amount']
            if any(x in description.lower() for x in ['petron','petronas','shell','bhpetrol','caltex'] ): 
                return 'Petrol'
            elif any(x in description.upper() for x in['TNG', 'MY50']):
                return 'TNG @ My50'
            elif any(x in description.upper() for x in['PENGURUSAN AIR SELANGOR']):
                return 'Water Bill'
            elif any(x in description.upper() for x in['INDAH WATER']):
                return 'Indah Water Bill'
            elif any(x in description.upper() for x in['TNB']):
                return 'Electric Bill'
            elif any(x in description.upper() for x in['PRUBSN']):
                return 'Insurance'
            elif any(x in description.upper() for x in['DIGI']):
                return 'Data'
            elif any(x in description.upper() for x in['YOUTUBE']):
                return 'Youtube Premium'
            elif any(x in description.upper() for x in['ADOBE']):
                return 'Lightroom'
            elif any(x in description.upper() for x in['HUUK']):
                return 'Barber'
            elif any(x in amount.upper() for x in['CR']):
                return 'Cash Rebate'
            else:
                return 'Parking @ Others'
        
        def summary(self,df):
            df['Amount'] = df['Amount'].str.replace('CR','').str.replace(',','').astype(float)
        
            #group by
            df = df.groupby(['Class']).agg({'Amount':'sum',
                                            'Date':'count'}).reset_index()
            df = df.rename(columns={'Date':'Count'})
            df['Amount'] = df['Amount'].round(2)
            return df

# def get_pdf():
#     files = os.listdir('statement_file')
#     pdf_files = [file for file in files if file.endswith('.pdf')]
#     print(pdf_files)
#     return os.path.join('statement_file',pdf_files[0]) if pdf_files else pdf_files[0]


# def main(bank_name,pdf_name):
#     stp = StatementParser(bank_name,pdf_name)
#     reader = PdfReader(pdf_name)   
#     if bank_name == 'UOB':
#         df_list = []
#         for i in range(5,len(reader.pages)+1): #assuming statement start from page 5
#             df = stp.parse_table(i)
#             df_list.append(df)
#         df = pd.concat(df_list)
#     df = df[df['Date']!='']
#     # df.to_csv('Extracted_statement_may.csv',index=False)
#     df['Class'] = df.apply(lambda x: stp.classify(x),axis=1)
    
#     processed_df = stp.summary(df)
#     print(processed_df)
#     Total = processed_df[processed_df['Class']!='Cash Rebate']['Amount'].sum().round(2)
#     Rebate = processed_df[processed_df['Class']=='Cash Rebate']['Amount'].sum().round(2)
#     print('Subtotal : ',Total)
#     print('Rebate : ',Rebate)
#     print('Total : ',round(Total-Rebate,2))
#     if Total == stp.get_statement_amount():
#         print('The Parsing is done Correctly')
#     else:
#         print('The Parsing is not done correctly')

#     return df

    # processed_df.to_csv(f'summary/Summary {bank_name} {statement_month}{datetime.now().year} Statement.csv',index=False)



# if __name__ == "__main__":
#     parser = argparse.ArgumentParser()
#     parser.add_argument("--bank_name", required=False, help="Bank Name for different parsing methods",
#                         default='UOB')
#     parser.add_argument("--statement_month", required=False, help="PDF Name")
#     var = parser.parse_args()
#     main(bank_name=var.bank_name,pdf_name=get_pdf() ,statement_month=var.statement_month if var.statement_month else datetime.now().month)