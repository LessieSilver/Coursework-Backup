import requests
import json
import os
from yadisk import YaDisk
from datetime import datetime
from typing import Dict, List, Optional


class CatImageBackup:

    def __init__(self, token: str, group_name: str):
        self.token = token
        self.group_name = group_name
        self.disk = YaDisk(token=token)
        self.uploaded_files = []

    def get_cat_image_with_text(self, text: str) -> Optional[bytes]:
        try:
            encoded_text = requests.utils.quote(text)
            url = f"https://cataas.com/cat/says/{encoded_text}"

            print(f"Запрашиваем изображение кота с текстом: '{text}'")
            print(f"URL: {url}")

            response = requests.get(url, timeout=30)
            response.raise_for_status()

            print("Изображение успешно получено!")
            return response.content

        except requests.exceptions.RequestException as e:
            print(f"Ошибка при получении изображения: {e}")
            return None

    def create_group_folder(self) -> bool:
        try:
            folder_path = f"/{self.group_name}"

            if self.disk.exists(folder_path):
                print(f"Папка '{self.group_name}' уже существует на Яндекс.Диске")
                return True

            self.disk.mkdir(folder_path)
            print(f"Папка '{self.group_name}' успешно создана на Яндекс.Диске")
            return True

        except Exception as e:
            print(f"Ошибка при создании папки: {e}")
            return False

    def upload_image_to_disk(self, image_data: bytes, filename: str) -> Optional[Dict]:
        try:
            file_path = f"/{self.group_name}/{filename}.jpg"

            if self.disk.exists(file_path):
                print(f"Файл '{filename}.jpg' уже существует. Генерируем уникальное имя...")
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                file_path = f"/{self.group_name}/{filename}_{timestamp}.jpg"
                filename = f"{filename}_{timestamp}"

            temp_filename = f"{filename}.jpg"

            try:
                with open(temp_filename, 'wb') as f:
                    f.write(image_data)

                with open(temp_filename, 'rb') as f:
                    self.disk.upload(f, file_path)

                file_info = self.disk.get_meta(file_path)

                file_data = {
                    "filename": f"{filename}.jpg",
                    "path": file_path,
                    "size": file_info.size if hasattr(file_info, 'size') else len(image_data),
                    "created": datetime.now().isoformat(),
                    "text": filename.split('_')[0] if '_' in filename else filename
                }

                print(f"Файл '{filename}.jpg' успешно загружен в папку '{self.group_name}'")
                return file_data

            finally:
                if os.path.exists(temp_filename):
                    os.remove(temp_filename)

        except Exception as e:
            print(f"Ошибка при загрузке файла '{filename}': {e}")
            return None

    def backup_cat_image(self, text: str) -> Optional[Dict]:
        print("\n" + "=" * 60)
        print(f"Начало обработки: '{text}'")
        print("=" * 60)

        image_data = self.get_cat_image_with_text(text)
        if not image_data:
            return None

        file_info = self.upload_image_to_disk(image_data, text)
        if file_info:
            self.uploaded_files.append(file_info)

        return file_info

    def save_json_report(self, filename: str = "backup_report.json"):
        report = {
            "group_name": self.group_name,
            "backup_date": datetime.now().isoformat(),
            "total_files": len(self.uploaded_files),
            "files": self.uploaded_files,
            "total_size": sum(f.get('size', 0) for f in self.uploaded_files)
        }

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)

            print(f"\nОтчет сохранен в файл: {filename}")
            print(f"Всего файлов загружено: {len(self.uploaded_files)}")
            print(f"Общий размер: {report['total_size']} байт")

        except Exception as e:
            print(f"Ошибка при сохранении JSON отчета: {e}")

    def close(self):
        if self.disk:
            self.disk.close()


def main():
    print("=" * 60)
    print("ПРОГРАММА РЕЗЕРВНОГО КОПИРОВАНИЯ ИЗОБРАЖЕНИЙ КОТОВ")
    print("=" * 60)

    print("\nВведите данные для работы программы:")

    text = input("\n1. Введите текст для картинки: ").strip()
    if not text:
        print("Ошибка: Текст не может быть пустым!")
        return

    token = input("2. Введите токен Яндекс.Диска: ").strip()
    if not token:
        print("Ошибка: Токен не может быть пустым!")
        return

    group_name = input("3. Введите название вашей группы в Нетологии: ").strip()
    if not group_name:
        print("Ошибка: Название группы не может быть пустым!")
        return

    backup = CatImageBackup(token=token, group_name=group_name)

    try:
        if not backup.create_group_folder():
            print("Не удалось создать папку. Завершение работы.")
            return

        file_info = backup.backup_cat_image(text)

        if file_info:
            backup.save_json_report("backup_report.json")

            print("\n" + "=" * 60)
            print("РЕЗЕРВНОЕ КОПИРОВАНИЕ ЗАВЕРШЕНО УСПЕШНО!")
            print("=" * 60)
            print(f"\nИзображение доступно на Яндекс.Диске:")
            print(f"Путь: {file_info['path']}")
            print(f"Размер: {file_info['size']} байт")
        else:
            print("\nОшибка при резервном копировании!")

    finally:
        backup.close()


def main_batch():
    print("=" * 60)
    print("ПАКЕТНОЕ РЕЗЕРВНОЕ КОПИРОВАНИЕ")
    print("=" * 60)

    token = input("\nВведите токен Яндекс.Диска: ").strip()
    group_name = input("Введите название группы: ").strip()

    texts = []
    print("\nВведите тексты для изображений (пустая строка для завершения):")

    while True:
        text = input(f"Текст #{len(texts) + 1}: ").strip()
        if not text:
            break
        texts.append(text)

    if not texts:
        print("Ошибка: Не введено ни одного текста!")
        return

    backup = CatImageBackup(token=token, group_name=group_name)

    try:
        if not backup.create_group_folder():
            print("Не удалось создать папку.")
            return

        for text in texts:
            backup.backup_cat_image(text)

        backup.save_json_report("backup_report_batch.json")

    finally:
        backup.close()


if __name__ == "__main__":
    main()