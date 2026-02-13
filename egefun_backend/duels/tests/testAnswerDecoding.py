from django.test import TestCase, TransactionTestCase
from duels.schema.checkAnswers import decode_answer_data
from utils import base64


class TestAnswerDecoder(TestCase):
    def test_answer_decoder(self):
        duel_id = 10
        chosen_options = "1, 3"
        time_spent = 6

        print(f"{duel_id}:{chosen_options}:{time_spent}")
        answers_data = base64(f"{duel_id}:{chosen_options}:{time_spent}")

        decoded_info = decode_answer_data(answers_data)

        assert decoded_info != None
        assert duel_id == decoded_info[0]
        assert chosen_options == decoded_info[1]
        assert time_spent == decoded_info[2]

