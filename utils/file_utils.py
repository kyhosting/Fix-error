import os
import re
import vobject
from typing import List, Tuple

class FileUtils:
    TEMP_DIR = "tmp"
    
    @staticmethod
    def ensure_temp_dir():
        os.makedirs(FileUtils.TEMP_DIR, exist_ok=True)
    
    @staticmethod
    def get_temp_path(user_id: int, filename: str) -> str:
        FileUtils.ensure_temp_dir()
        return os.path.join(FileUtils.TEMP_DIR, f"{user_id}_{filename}")
    
    @staticmethod
    def cleanup_temp_files(user_id: int):
        if not os.path.exists(FileUtils.TEMP_DIR):
            return
        
        for filename in os.listdir(FileUtils.TEMP_DIR):
            if filename.startswith(f"{user_id}_"):
                filepath = os.path.join(FileUtils.TEMP_DIR, filename)
                try:
                    os.remove(filepath)
                except:
                    pass
    
    @staticmethod
    def remove_file(filepath: str):
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except:
                pass
    
    @staticmethod
    def read_txt_numbers(filepath: str) -> List[str]:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        numbers = re.findall(r'\d+', content)
        return numbers
    
    @staticmethod
    def read_vcf_contacts(filepath: str) -> List:
        with open(filepath, 'r', encoding='utf-8') as f:
            vcf_content = f.read()
        return list(vobject.readComponents(vcf_content))
    
    @staticmethod
    def create_vcf_entry(phone: str, contact_name: str) -> str:
        phone_str = str(phone).strip()
        if not phone_str.startswith('+') and not phone_str.startswith('0'):
            phone_str = '+' + phone_str
        
        return f"""BEGIN:VCARD
VERSION:3.0
FN:{contact_name}
TEL;TYPE=CELL:{phone_str}
END:VCARD

"""
    
    @staticmethod
    def create_vcf_file(filepath: str, numbers: List[str], contact_prefix: str):
        with open(filepath, 'w', encoding='utf-8') as f:
            for i, phone in enumerate(numbers, start=1):
                entry = FileUtils.create_vcf_entry(phone, f"{contact_prefix} {str(i).zfill(4)}")
                f.write(entry)
    
    @staticmethod
    def extract_vcf_to_txt(vcf_path: str, txt_path: str) -> int:
        contacts = FileUtils.read_vcf_contacts(vcf_path)
        
        with open(txt_path, 'w', encoding='utf-8') as f:
            count = 0
            for vcard in contacts:
                if hasattr(vcard, 'tel'):
                    for tel in vcard.tel_list:
                        f.write(tel.value + '\n')
                        count += 1
        
        return count
    
    @staticmethod
    def split_txt_file(filepath: str, split_value: int, mode: str, output_name: str, file_prefix: int, user_id: int) -> List[str]:
        numbers = FileUtils.read_txt_numbers(filepath)
        total = len(numbers)
        
        if mode == "PER KONTAK":
            per_file = split_value
            num_files = (total + per_file - 1) // per_file
        else:
            num_files = split_value
            per_file = (total + num_files - 1) // num_files
        
        output_files = []
        for i in range(num_files):
            start_idx = i * per_file
            end_idx = min(start_idx + per_file, total)
            chunk = numbers[start_idx:end_idx]
            
            if chunk:
                output_path = FileUtils.get_temp_path(user_id, f"{output_name}{file_prefix + i}.txt")
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(chunk))
                output_files.append(output_path)
        
        return output_files
    
    @staticmethod
    def split_vcf_file(filepath: str, split_value: int, mode: str, output_name: str, file_prefix: int, contact_prefix: int, user_id: int) -> List[str]:
        contacts = FileUtils.read_vcf_contacts(filepath)
        total = len(contacts)
        
        if mode == "PER KONTAK":
            per_file = split_value
            num_files = (total + per_file - 1) // per_file
        else:
            num_files = split_value
            per_file = (total + num_files - 1) // num_files
        
        output_files = []
        global_index = contact_prefix
        
        for i in range(num_files):
            start_idx = i * per_file
            end_idx = min(start_idx + per_file, total)
            chunk = contacts[start_idx:end_idx]
            
            if chunk:
                output_path = FileUtils.get_temp_path(user_id, f"{output_name}{file_prefix + i}.vcf")
                with open(output_path, 'w', encoding='utf-8') as f:
                    for contact in chunk:
                        if hasattr(contact, 'fn'):
                            clean_name = re.sub(r'\d+', '', contact.fn.value).strip()
                            contact.fn.value = f'{clean_name} {str(global_index).zfill(2)}'
                        f.write(contact.serialize())
                        global_index += 1
                output_files.append(output_path)
        
        return output_files
    
    @staticmethod
    def merge_txt_files(filepaths: List[str], output_path: str) -> int:
        total = 0
        with open(output_path, 'w', encoding='utf-8') as outfile:
            for fpath in filepaths:
                with open(fpath, 'r', encoding='utf-8') as infile:
                    content = infile.read()
                    outfile.write(content + '\n')
                    total += len(re.findall(r'\d+', content))
        return total
    
    @staticmethod
    def merge_vcf_files(filepaths: List[str], output_path: str) -> int:
        all_contacts = []
        for fpath in filepaths:
            contacts = FileUtils.read_vcf_contacts(fpath)
            all_contacts.extend(contacts)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for contact in all_contacts:
                f.write(contact.serialize())
        
        return len(all_contacts)

file_utils = FileUtils()
