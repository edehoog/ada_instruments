import qrcode
from fpdf import FPDF
import os
from os.path import isfile, join
import datetime
import json


class SampleIDGenerator:
    def __init__(self, sample_data, qrcode_path):
        self.sample_data = sample_data
        self.qrcodes_path = qrcode_path
        self.stored_value = None
        self.stickers = 140
        self.unique_file_name = None
        self.initialize()

    def initialize(self):
        """
        Loads the previous stored value (last used sample ID + 1) from JSON file and deletes the last pdf.
        """
        try:
            with open(self.sample_data, "r") as file:
                stored_data = json.load(file)
                self.stored_value = stored_data["value"]
                os.remove(stored_data["file_name"])
        except (FileNotFoundError, KeyError):
            self.stored_value = 0

    def generate_sample_ids(self):
        """
        Creates QR codes with values in the range from the stored value to the number of available stickers. Creates the
        unique file name for the pdf that will be populated with all the QR codes. Updates the value in the json file.
        """
        updated_value = self.stored_value + self.stickers

        for sample_id in range(self.stored_value, updated_value):
            img = self._generate_qr_code(sample_id)
            img.save('qrcodes/{0}.png'.format(sample_id))

        self.unique_file_name = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".pdf"

        with open(self.sample_data, "w") as file:
            json.dump({"value": updated_value, "file_name": self.unique_file_name}, file)

        self._edit_template()

    @staticmethod
    def _generate_qr_code(sample_id):
        """
        Generates a unique QR code given a sample ID.

        :param sample_id: The sample ID value that will be stored in the QR code.
        :return: The QR code path.
        """
        qr = qrcode.QRCode(version=1, box_size=10, border=3)
        qr.add_data(sample_id)
        qr.make(fit=True)
        img = qr.make_image(fill='black', back_color='white')
        return img

    def _edit_template(self):
        """
        Creates the PDF file to be printed.
        """
        pdf = FPDF()
        pdf.set_auto_page_break(False)
        pdf.set_font('Arial', 'B', 7)
        qrcodes = [f for f in os.listdir(self.qrcodes_path) if isfile(join(self.qrcodes_path, f))]
        sorted_qrcodes = sorted(qrcodes, key=lambda x: int(x.split(".")[0]))
        pdf.add_page()
        qr_code_size = 19
        counter = 9
        qrcode = 0

        for i in range(0, 14):
            for j in range(0, 10):
                offset = 1.5 + (qr_code_size + 0.5) * i
                qrcode_path = join(self.qrcodes_path, sorted_qrcodes[qrcode])
                pdf.image(qrcode_path, counter, offset, qr_code_size, qr_code_size)
                pdf.set_xy(counter, offset + qr_code_size - 4)
                pdf.cell(20, 7, sorted_qrcodes[qrcode].strip(".png"), 0, 1, align="C")
                os.remove(qrcode_path)
                counter += qr_code_size + 0.8
                qrcode += 1
            counter = 9

        pdf.output(self.unique_file_name, "F")


if __name__ == "__main__":
    sidg = SampleIDGenerator(sample_data="C:/Users/User/PycharmProjects/ada_instruments/packages/sample_id_reader/ada_instruments/sample_id_reader/scripts/sample_data.json",
                             qrcode_path="C:/Users/User/PycharmProjects/ada_instruments/packages/sample_id_reader/ada_instruments/sample_id_reader/scripts/qrcodes")
    sidg.generate_sample_ids()
