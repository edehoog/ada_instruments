"""
This file contains a list of services, with their inputs and outputs, that can be requested of the MT XPR Balance,
according to the unique WSDL file exported from the XPR225DR balance.

For use with scripts to automate XPR Balance processes through a local network.

For documentation on the methods here, see mt_xpr_balance_services_documentation.
"""


class Session:
    type = "BasicHttpBinding_ISessionService"

    OpenSession = "OpenSession"
    CloseSession = "CloseSession"
    Cancel = "Cancel"


class Weighing:
    type = "BasicHttpBinding_IWeighingService"

    GetWeightRepeatedAsync = "GetWeightRepeatedAsync"
    GetWeightAsync = "GetWeightAsync"
    GetWeight = "GetWeight"
    Zero = "Zero"
    Tare = "Tare"
    SetPretareValue = "SetPretareValue"
    ClearPretareValue = "ClearPretareValue"


class WeighingTask:
    type = "BasicHttpBinding_IWeighingTaskService"

    GetListOfMethods = "GetListOfMethods"
    StartTask = "StartTask"
    CancelCurrentTask = "CancelCurrentTask"
    CompleteCurrentTask = "CompleteCurrentTask"
    ResumeTask = "ResumeTask"
    GetTargetValueAndTolerances = "GetTargetValueAndTolerances"
    SetTargetValueAndTolerances = "SetTargetValueAndTolerances"
    ClearTargetValueAndTolerances = "ClearTargetValueAndTolerances"
    GetTaskAndResultIds = "GetTaskAndResultIds"
    SetTaskAndResultIds = "SetTaskAndResultIds"
    SetUnit = "SetUnit"
    AddToProtocol = "AddToProtocol"
    SetActiveWeighingItem = "SetActiveWeighingItem"
    GetWeighingItems = "GetWeighingItems"


class UserInteraction:
    type = "BasicHttpBinding_IUserInteractionService"

    ForwardBarcodeScannerInputAsync = "ForwardBarcodeScannerInputAsync"
    RedirectUiKeyPressEventsAsync = "RedirectUiKeyPressEventsAsync"
    SetUserInteractionOnUi = "SetUserInteractionOnUi"


class ToleranceProfile:
    type = "BasicHttpBinding_IToleranceProfileService"

    GetListOfProfiles = "GetListOfProfiles"
    GetActiveProfile = "GetActiveProfile"
    SetActiveProfile = "SetActiveProfile"
    GetSettings = "GetSettings"


class RoutineTest:
    type = "BasicHttpBinding_IRoutineTestService"

    GetListOfRoutineTests = "GetListOfRoutineTests"
    StartRoutineTestAsync = "StartRoutineTestAsync"
    StartTestWithBuiltInWeightAsync = "StartTestWithBuiltInWeightAsync"


class Notification:
    type = "BasicHttpBinding_INotificationService"

    GetNotifications = "GetNotifications"


class Feeder:
    type = "BasicHttpBinding_IFeederService"

    ConfigureFeedRate = "ConfigureFeedRate"
    VibrateUntilLightBarrierSignal = "VibrateUntilLightBarrierSignal"
    VibrateUntilStop = "VibrateUntilStop"
    Discharge = "Discharge"
    StopFeeder = "StopFeeder"


class DraftShields:
    type = "BasicHttpBinding_IDraftShieldsService"

    GetPosition = "GetPosition"
    SetPosition = "SetPosition"


class DosingAutomation:
    type = "BasicHttpBinding_IDosingAutomationService"

    ReadDosingHead = "ReadDosingHead"
    WriteDosingHead = "WriteDosingHead"
    StartExecuteDosingJobListAsync = "StartExecuteDosingJobListAsync"
    ConfirmDosingJobAction = "ConfirmDosingJobAction"
    CancelCurrentDosingJobListAsync = "CancelCurrentDosingJobListAsync"


class Basic:
    type = "BasicHttpBinding_IBasicService"

    Beep = "Beep"
    GetDeviceInformation = "GetDeviceInformation"
    WakeupFromStandby = "WakeupFromStandby"
    GoToStandby = "GoToStandby"
    SetDateAndTime = "SetDateAndTime"
    ShowCustomTextOnDisplay = "ShowCustomTextOnDisplay"
    ClearCustomTextOnDisplay = "ClearCustomTextOnDisplay"
    PrintTextOnStripPrinter = "PrintTextOnStripPrinter"
    RegisterForEvents = "RegisterForEvents"


class Authentication:
    type = "BasicHttpBinding_IAuthenticationService"

    LoginUser = "LoginUser"
    LogoutUser = "LogoutUser"


class Adjustment:
    type = "BasicHttpBinding_IAdjustmentService"

    GetAdjustmentStrategy = "GetAdjustmentStrategy"
    SetAdjustmentStrategy = "SetAdjustmentStrategy"
    StartAdjustmentAsync = "StartAdjustmentAsync"
