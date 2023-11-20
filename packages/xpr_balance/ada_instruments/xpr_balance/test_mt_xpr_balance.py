import unittest
import mt_xpr_balance as mtxpr
import mt_xpr_balance_services as Service
import logging


class TestMTXPRBalance(unittest.TestCase):

    def test_wake(self):
        balance = mtxpr.MTXPRBalance()
        balance.wake()

    def test_adjustment(self):
        balance = mtxpr.MTXPRBalance()
        balance.request(Service.Adjustment.type, Service.Adjustment.StartAdjustmentAsync)

    def test_weigh(self):
        balance = mtxpr.MTXPRBalance()
        print(balance._weigh())

    def test_sleep(self):
        balance = mtxpr.MTXPRBalance()
        balance.sleep()

    def test_doors(self):
        balance = mtxpr.MTXPRBalance()
        doors = mtxpr.MTXPRBalanceDoors
        balance.control_door(doors.left, 'open')


class TestMTXPRBalanceWorkflow(unittest.TestCase):

    def test_dosing_workflow(self):
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.DEBUG)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)
        logger.addHandler(console_handler)

        balance = mtxpr.MTXPRBalance()

        for i in range(1):
            substance = 'Cu Nanoparticles'
            requested_amount_mg = 10
            tolerance = 0.01

            logger.info(f'Automated dosing started: dosing {requested_amount_mg} mg of {substance}, '
                        f'at {tolerance*100}% tolerance.')
            balance.start_automated_dosing(substance_name=substance,
                                           dose_amount_mg=requested_amount_mg,
                                           lower_tolerance=tolerance,
                                           upper_tolerance=tolerance)

            substance = 'IPA'
            requested_amount_mg = 10000
            tolerance = 0.01

            logger.info(f'Automated dosing started: dosing {requested_amount_mg} mg of {substance}, '
                        f'at {tolerance * 100}% tolerance.')
            balance.start_automated_dosing(substance_name=substance,
                                           dose_amount_mg=requested_amount_mg,
                                           lower_tolerance=tolerance,
                                           upper_tolerance=tolerance)

            logger.info(str(i + 1) + ' trial(s) completed.')

        balance.export_dosing_log()
