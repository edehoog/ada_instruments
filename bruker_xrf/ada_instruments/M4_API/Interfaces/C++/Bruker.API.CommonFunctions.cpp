/*
Bruker.API.CommonFunctions.cpp
Implementation for Bruker CommonFunctions used by Esprit- and M4-API 

Microsoft Visual Studio 2015
*/

#include <windows.h>
#include <stdio.h>
#include "Bruker.API.CommonFunctions.h"

// type definitions for callback functions
typedef __int32 (WINAPI *PSetLanguage)(char* Language);
typedef __int32 (WINAPI *PQueryServers)(char* pServerList, __int32 BufSize);
typedef __int32 (WINAPI *PQueryUser)(char* pServer, char* pClientBuf, __int32 BufSize);
typedef __int32 (WINAPI *POpenClient)(char* pServer, char* pUser, char* pPassword, bool StartNew, bool GUI, unsigned __int32& CID);
typedef __int32 (WINAPI *POpenClientEx)(char* pServer, char* pUser, char* pPassword, const TOpenClientOptions& Options, unsigned __int32& CID);
typedef __int32 (WINAPI *POpenClientTCP)(char* pServer, char* pUser, char* pPassword, char* pHost, WORD Port, const TOpenClientOptions Options, unsigned __int32& CID);
typedef __int32 (WINAPI *PQueryInfo)(unsigned __int32 CID, char* pInfo, __int32 BufSize);
typedef __int32 (WINAPI *PCloseConnection)(unsigned __int32 CID);
typedef __int32 (WINAPI *PCloseClient)(unsigned __int32 CID);
typedef __int32 (WINAPI *PGetDebugErrorString)(unsigned int CID, int aError, char* pErrorStr, int& BufSize);
typedef __int32 (WINAPI *PWriteDebugErrorStringToLog)(unsigned int CID, int aError);
typedef __int32 (WINAPI *PCheckConnection)(unsigned __int32 CID);
typedef __int32 (WINAPI *PCombineSpectrometer)(unsigned __int32 CID, __int32 Devices);
typedef __int32 (WINAPI *PGetSpectrometerStatus)(unsigned int CID, int SPU, TRTSpectrometerStatus& Status);
typedef __int32 (WINAPI *PSetDetectorCoolingMode)(unsigned int CID, int SPU, int Det, int aCoolingMode);
typedef __int32 (WINAPI *PResetSpectrometerInterlock)(unsigned int CID, int SPU);
typedef __int32 (WINAPI *PStartSpectrumMeasurement)(unsigned __int32 CID, __int32 Device, unsigned __int32 RealTime);
typedef __int32 (WINAPI *PStartSpectrumLifeTimeMeasurement)(unsigned __int32 CID, __int32 Device, unsigned __int32 LifeTime);
typedef __int32 (WINAPI *PStartSpectrumCounterMeasurement)(unsigned __int32 CID, __int32 SPU, double StartEnergy, double EndEnergy, unsigned __int32 Counts);
typedef __int32 (WINAPI *PStopSpectrumMeasurement)(unsigned __int32 CID, __int32 Device);
typedef __int32 (WINAPI *PGetSpectrumMeasureState)(unsigned __int32 CID, __int32 Device, bool& Running, double& State, double& PulseRate);
typedef __int32 (WINAPI *PGetSpectrumMeasureStateEx)(unsigned __int32 CID, __int32 Device, bool& Running, double& State, double& PulseRate, __int32& RealTime);
typedef __int32 (WINAPI *PReadSpectrum)(unsigned __int32 CID, __int32 Device);
typedef __int32 (WINAPI *PGetSpectrometerConfiguration)(unsigned __int32 CID, __int32 SPU, unsigned __int32& MaxEnergy, unsigned __int32& PulseThroughput);
typedef __int32 (WINAPI *PGetSpectrometerConfigurationEx)(unsigned int CID, int SPU, int Det, unsigned int& MaxEnergyIndex, unsigned int& PulseThroughputIndex);
typedef __int32 (WINAPI *PSetSpectrometerConfiguration)(unsigned int CID, int SPU, int Det, const unsigned int MaxEnergyIndex, const unsigned int PulseThroughputIndex);
typedef __int32 (WINAPI *PSetActiveDetectors)(unsigned int CID, int SPU, const unsigned int Detectors);
typedef __int32 (WINAPI *PGetActiveDetectors)(unsigned int CID, int SPU, unsigned int& Detectors);
typedef __int32 (WINAPI *PGetAvailableDetectors)(unsigned int CID, int SPU, unsigned int& Detectors);
typedef __int32 (WINAPI *PGetAvailableWDSDetectors)(unsigned int CID, int SPU, unsigned int& Detectors);
typedef __int32 (WINAPI *PGetHardwareConfiguration)(unsigned int CID, TRTHardwareConfiguration& aHardwareConfiguration);
typedef __int32 (WINAPI *PCalibrateSpectrometer)(unsigned __int32 CID, __int32 Device, bool ShowProgress, PRTCalibSettings Settings, PRTCalibResults Results);
typedef __int32 (WINAPI *PGetSpectrometerParam)(unsigned __int32 CID, __int32 Device, char* ParamName, char* ParamType, void* Buffer, __int32 BufSize);
typedef __int32 (WINAPI *PGetSpectrometerCount)(unsigned int CID, int& Value);
typedef __int32 (WINAPI *PGetSpectrometerRanges)(unsigned int CID, int SPU, int Det, TRTDetectorRanges& aDetectorSettings);
typedef __int32 (WINAPI *PGetSpectrometerParams)(unsigned __int32 CID, __int32 SPU, void* Buffer, __int32& BufSize);
typedef __int32 (WINAPI *PGetSpectrum)(unsigned __int32 CID, __int32 Buffer, PRTSpectrumHeaderRec pSpectrumBuf, __int32 BufSize);
typedef __int32 (WINAPI *PQuantifySpectrum)(unsigned __int32 CID, __int32 Buffer, char* pMethodName, char* pParams, char* pResultBuf, __int32 ResultBufSize);
typedef __int32 (WINAPI *PSendRCLCommand)(unsigned __int32 CID, __int32 Device, char* pCommand, char* pAnswer, __int32 AnswerBufSize);
typedef __int32 (WINAPI *PSendRCLCommandOnly)(unsigned __int32 CID, __int32 Device, char* Command);
typedef __int32 (WINAPI *PReceiveRCLAnswer)(unsigned __int32 CID, __int32 Device, char* Answer, __int32 AnswerBufSize);
typedef __int32 (WINAPI *PLockSpectrometer)(unsigned __int32 CID, __int32 Device);
typedef __int32 (WINAPI *PUnlockSpectrometer)(unsigned __int32 CID, __int32 Device);
typedef __int32 (WINAPI *PLoadSpectrum)(unsigned __int32 CID, char* pFileName);
typedef __int32 (WINAPI *PPutSpectrum)(unsigned __int32 CID, void* Spectrum, __int32 BufSize);
typedef __int32 (WINAPI *PSaveSpectrum)(unsigned __int32 CID, __int32 Buffer, char* pFileName);
typedef __int32 (WINAPI *PCreateSpectrum)(char* SpectrometerParams, PRTSpectrumHeaderRec SpectrumData, char* ResultData, __int32& ResultSize);
typedef __int32 (WINAPI *PGetCorrectedSpectrum)(char* SpectrometerParams, PRTSpectrumHeaderRec Spectrum, double* ResultData);
typedef __int32 (WINAPI *PShowSpectrum)(unsigned __int32 CID, __int32 Buffer, char* Name);
typedef __int32 (WINAPI *PDeleteSpectrum)(unsigned __int32 CID, char* aName);
typedef __int32 (WINAPI *PGetSpectrumGraphic)(unsigned __int32 CID, int Buffer, int Width, int Height, char* Format, void* ResultBuf, unsigned int& ResultBufSize);
typedef __int32 (WINAPI *PGetHardwareProfiles)(unsigned __int32 CID, char* pProfiles, __int32 BufSize);
typedef __int32 (WINAPI *PSetHardwareProfile)(unsigned __int32 CID, char* pProfile);
typedef __int32 (WINAPI *PGetQuantificationMethods)(unsigned __int32 CID, bool AutomaticOnly, char* pMethods, __int32 BufSize);
typedef __int32 (WINAPI *PGetQuantificationMethodElements)(unsigned __int32 CID, char* MethodName, char* ElementBuffer, __int32 BufSize);
typedef __int32 (WINAPI *PEditQuantificationMethod)(unsigned __int32 CID, char* MethodName);
typedef __int32 (WINAPI *PCopyQuantificationMethod)(unsigned __int32 CID, char* MethodName, char* TargetName, bool ToProfile);
typedef __int32 (WINAPI *PGetRegionForElement)(unsigned __int32 CID, __int32 Buffer, char* Params, char* ResultBuf, __int32 ResultBufSize);
typedef __int32 (WINAPI *PXRayTubeSetConfiguration)(unsigned int CID, int Tube, unsigned int HighVoltage, unsigned int Current, unsigned int FilterIndex);
typedef __int32 (WINAPI *PXRayTubeGetState)(unsigned int CID, int Tube, unsigned int& HighVoltage, unsigned int& Current, unsigned int& FilterIndex, bool& ShutterOpen);
typedef __int32 (WINAPI *PXRayTubeOpenShutter)(unsigned int CID, int Tube);
typedef __int32 (WINAPI *PXRayTubeCloseShutter)(unsigned int CID, int Tube);
typedef __int32 (WINAPI *PXRayTubeHVOn)(unsigned int CID, int Tube, int DestHV, int DestCurrent, bool HVOn);
typedef __int32 (WINAPI *PXRaySetActiveTube)(unsigned int CID, int Tube);
typedef __int32 (WINAPI *PXRayGetActiveTube)(unsigned int CID, int& Tube);
typedef __int32 (WINAPI *PSetImageExportParameter)(unsigned int CID, int ExportImageWidth, bool ExportWithOverlay);
typedef __int32 (WINAPI *PHyMapStop)(unsigned __int32 CID, bool WaitForFrameEnd);
typedef __int32 (WINAPI *PHyMapClearDatabase)(unsigned int CID);
typedef __int32 (WINAPI *PHyMapGetState)(unsigned __int32 CID, bool& Running, double& MeasureState);
typedef __int32 (WINAPI *PHyMapGetStateEx)(unsigned __int32 CID, bool& Running, double& MeasureState, __int32& CurrentLine);
typedef __int32 (WINAPI *PHyMapGetXYSpectrum)(unsigned __int32 CID, __int32 X, __int32 Y, bool Corrected, PRTSpectrumHeaderRec SpectrumBuffer, __int32 BufferSize);
typedef __int32 (WINAPI *PHyMapGetLineSpectra)(unsigned __int32 CID, __int32 X, __int32 Y, __int32 Count, bool Corrected, PPointerArray SpectrumBuffer, __int32& BufferSize);
typedef __int32 (WINAPI *PHyMapQuantifySpectra)(unsigned __int32 CID, PPointArray Points, __int32 PointCount, __int32 Binning, char* MethodName, char* Params, char* ResultBuf, __int32 ResultBufSize);
typedef __int32 (WINAPI *PHyMapSaveToFile)(unsigned __int32 CID, char* aFileName);
typedef __int32 (WINAPI *PHyMapLoadFromFile)(unsigned _int32 CID, char* aFileName, int& Width, int& Height, int& DetCount, int& ImgCount);
typedef __int32 (WINAPI *PHyMapGetMaxPixelSpectrum)(unsigned int CID, PRTSpectrumHeaderRec SpectrumBuffer, int BufferSize);
typedef __int32 (WINAPI *PHyMapAutoIdent)(unsigned int CID, char* pMethodName, char* pElementBuffer, int ElementBufSize);
typedef __int32 (WINAPI *PHyMapGetImage)(unsigned int CID, char* Format, int ImgChannel, void* Buffer, unsigned int& BufferSize);
typedef __int32 (WINAPI *PHyMapGetElementData)(unsigned int CID, int ElementIndex, void* Buffer, unsigned int& BufferSize);
typedef __int32 (WINAPI *PHyMapGetElementImage)(unsigned int CID, char* Format, int ElementIndex, void* Buffer, unsigned int& BufferSize);
typedef __int32 (WINAPI *PHyMapGetMixedMapImage)(unsigned int CID, char* Format, void* Buffer, unsigned int& BufferSize);
typedef __int32 (WINAPI *PHyMapSaveImage)(unsigned int CID, int ImgChannel, char* aFileName);
typedef __int32 (WINAPI *PHyMapSaveElementImage)(unsigned int CID, int ElementIndex, char* aFileName);
typedef __int32 (WINAPI *PHyMapSaveMixedMapImage)(unsigned int CID, char* aFileName);

// DLL Handle
HMODULE hDllBaseAddress;

// global callback function pointers
PSetLanguage pSetLanguage = NULL;
PQueryServers pQueryServers = NULL;
PQueryUser pQueryUser = NULL;
POpenClient pOpenClient = NULL;
POpenClientEx pOpenClientEx = NULL;
POpenClientTCP pOpenClientTCP = NULL;
PQueryInfo pQueryInfo = NULL;
PCloseConnection pCloseConnection = NULL;
PCloseClient pCloseClient = NULL;
PGetDebugErrorString pGetDebugErrorString = NULL;
PWriteDebugErrorStringToLog pWriteDebugErrorStringToLog = NULL;
PCheckConnection pCheckConnection = NULL;
PCombineSpectrometer pCombineSpectrometer = NULL;
PGetSpectrometerStatus pGetSpectrometerStatus = NULL;
PSetDetectorCoolingMode pSetDetectorCoolingMode = NULL;
PResetSpectrometerInterlock pResetSpectrometerInterlock = NULL;
PStartSpectrumMeasurement pStartSpectrumMeasurement = NULL;
PStartSpectrumLifeTimeMeasurement pStartSpectrumLifeTimeMeasurement = NULL;
PStartSpectrumCounterMeasurement pStartSpectrumCounterMeasurement = NULL;
PStopSpectrumMeasurement pStopSpectrumMeasurement = NULL;
PGetSpectrumMeasureState pGetSpectrumMeasureState = NULL;
PGetSpectrumMeasureStateEx pGetSpectrumMeasureStateEx = NULL;
PReadSpectrum pReadSpectrum = NULL;
PGetSpectrometerConfiguration pGetSpectrometerConfiguration = NULL;
PGetSpectrometerConfigurationEx pGetSpectrometerConfigurationEx = NULL;
PSetSpectrometerConfiguration pSetSpectrometerConfiguration = NULL;
PSetActiveDetectors pSetActiveDetectors = NULL;
PGetActiveDetectors pGetActiveDetectors = NULL;
PGetAvailableDetectors pGetAvailableDetectors = NULL;
PGetAvailableWDSDetectors pGetAvailableWDSDetectors = NULL;
PGetHardwareConfiguration pGetHardwareConfiguration = NULL;
PCalibrateSpectrometer pCalibrateSpectrometer = NULL;
PGetSpectrometerParam pGetSpectrometerParam = NULL;
PGetSpectrometerCount pGetSpectrometerCount = NULL;
PGetSpectrometerRanges pGetSpectrometerRanges = NULL;
PGetSpectrometerParams pGetSpectrometerParams = NULL;
PGetSpectrum pGetSpectrum = NULL;
PQuantifySpectrum pQuantifySpectrum = NULL;
PSendRCLCommand pSendRCLCommand = NULL;
PSendRCLCommandOnly pSendRCLCommandOnly = NULL;
PReceiveRCLAnswer pReceiveRCLAnswer = NULL;
PLockSpectrometer pLockSpectrometer = NULL;
PUnlockSpectrometer pUnlockSpectrometer = NULL;
PLoadSpectrum pLoadSpectrum = NULL;
PPutSpectrum pPutSpectrum = NULL;
PSaveSpectrum pSaveSpectrum = NULL;
PCreateSpectrum pCreateSpectrum = NULL;
PGetCorrectedSpectrum pGetCorrectedSpectrum = NULL;
PShowSpectrum pShowSpectrum = NULL;
PDeleteSpectrum pDeleteSpectrum = NULL;
PGetSpectrumGraphic pGetSpectrumGraphic = NULL;
PGetHardwareProfiles pGetHardwareProfiles = NULL;
PSetHardwareProfile pSetHardwareProfile = NULL;
PGetQuantificationMethods pGetQuantificationMethods = NULL;
PGetQuantificationMethodElements pGetQuantificationMethodElements = NULL;
PEditQuantificationMethod pEditQuantificationMethod = NULL;
PCopyQuantificationMethod pCopyQuantificationMethod = NULL;
PGetRegionForElement pGetRegionForElement = NULL;
PXRayTubeSetConfiguration pXRayTubeSetConfiguration = NULL;
PXRayTubeGetState pXRayTubeGetState = NULL;
PXRayTubeOpenShutter pXRayTubeOpenShutter = NULL;
PXRayTubeCloseShutter pXRayTubeCloseShutter = NULL;
PXRayTubeHVOn pXRayTubeHVOn = NULL;
PXRaySetActiveTube pXRaySetActiveTube = NULL;
PXRayGetActiveTube pXRayGetActiveTube = NULL;
PSetImageExportParameter pSetImageExportParameter = NULL;
PHyMapStop pHyMapStop = NULL;
PHyMapClearDatabase pHyMapClearDatabase = NULL;
PHyMapGetState pHyMapGetState = NULL;
PHyMapGetStateEx pHyMapGetStateEx = NULL;
PHyMapGetXYSpectrum pHyMapGetXYSpectrum = NULL;
PHyMapGetLineSpectra pHyMapGetLineSpectra = NULL;
PHyMapQuantifySpectra pHyMapQuantifySpectra = NULL;
PHyMapSaveToFile pHyMapSaveToFile = NULL;
PHyMapLoadFromFile pHyMapLoadFromFile = NULL;
PHyMapGetMaxPixelSpectrum pHyMapGetMaxPixelSpectrum = NULL;
PHyMapAutoIdent pHyMapAutoIdent = NULL;
PHyMapGetImage pHyMapGetImage = NULL;
PHyMapGetElementData pHyMapGetElementData = NULL;
PHyMapGetElementImage pHyMapGetElementImage = NULL;
PHyMapGetMixedMapImage pHyMapGetMixedMapImage = NULL;
PHyMapSaveImage pHyMapSaveImage = NULL;
PHyMapSaveElementImage pHyMapSaveElementImage = NULL;
PHyMapSaveMixedMapImage pHyMapSaveMixedMapImage = NULL;

bool LoadCommonFunctions(LPCTSTR LibFile)
{
	hDllBaseAddress = LoadLibrary(LibFile);

	if (!hDllBaseAddress)
	{
		DWORD lastError = GetLastError();
		TCHAR buf[200];
		int j = _stprintf_s(buf, 200, _T("CommonFunctions.cpp: Failed to load DLL %s \n"), LibFile);
		j += _stprintf_s(buf + j, 200 - j, _T("CommonFunctions.cpp: ErrorCode: %d \n"), lastError);
		OutputDebugString(buf);
		return false;
	}

	pSetLanguage = (PSetLanguage)GetProcAddress(hDllBaseAddress, "SetLanguage");
	if (!pSetLanguage) OutputDebugString(_T("Failed to Load DLL function SetLanguage\n"));

	pQueryServers = (PQueryServers)GetProcAddress(hDllBaseAddress, "QueryServers");
	if (!pQueryServers) OutputDebugString(_T("Failed to load DLL function QueryServers\n"));

	pQueryUser = (PQueryUser)GetProcAddress(hDllBaseAddress, "QueryUser");
	if (!pQueryUser) OutputDebugString(_T("Failed to load DLL function QueryUser\n"));

	pOpenClient = (POpenClient)GetProcAddress(hDllBaseAddress, "OpenClient");
	if (!pOpenClient) OutputDebugString(_T("Failed to load DLL function OpenClient\n"));

	pOpenClientEx = (POpenClientEx)GetProcAddress(hDllBaseAddress, "OpenClientEx");
	if (!pOpenClientEx) OutputDebugString(_T("Failed to load DLL function OpenClientEx\n"));

	pOpenClientTCP = (POpenClientTCP)GetProcAddress(hDllBaseAddress, "OpenClientTCP");
	if (!pOpenClientTCP) OutputDebugString(_T("Failed to load DLL function OpenClientTCP\n"));

	pQueryInfo = (PQueryInfo)GetProcAddress(hDllBaseAddress, "QueryInfo");
	if (!pQueryInfo) OutputDebugString(_T("Failed to load DLL function QueryInfo\n"));

	pCloseConnection = (PCloseConnection)GetProcAddress(hDllBaseAddress, "CloseConnection");
	if (!pCloseConnection) OutputDebugString(_T("Failed to load DLL function CloseConnection\n"));

	pCloseClient = (PCloseClient)GetProcAddress(hDllBaseAddress, "CloseClient");
	if (!pCloseClient) OutputDebugString(_T("Failed to load DLL function CloseClient\n"));

	pGetDebugErrorString = (PGetDebugErrorString)GetProcAddress(hDllBaseAddress, "GetDebugErrorString");
	if (!pGetDebugErrorString) OutputDebugString(_T("Failed to load DLL function GetDebugErrorString\n"));

	pWriteDebugErrorStringToLog = (PWriteDebugErrorStringToLog)GetProcAddress(hDllBaseAddress, "WriteDebugErrorStringToLog");
	if (!pWriteDebugErrorStringToLog) OutputDebugString(_T("Failed to load DLL function WriteDebugErrorStringToLog\n"));

	pCheckConnection = (PCheckConnection)GetProcAddress(hDllBaseAddress, "CheckConnection");
	if (!pCheckConnection) OutputDebugString(_T("Failed to load DLL function CheckConnection\n"));

	pCombineSpectrometer = (PCombineSpectrometer)GetProcAddress(hDllBaseAddress, "CombineSpectrometer");
	if (!pCombineSpectrometer) OutputDebugString(_T("Failed to load DLL function CombineSpectrometer\n"));

	pGetSpectrometerStatus = (PGetSpectrometerStatus)GetProcAddress(hDllBaseAddress, "GetSpectrometerStatus");
	if (!pGetSpectrometerStatus) OutputDebugString(_T("Failed to load DLL function GetSpectrometerStatus\n"));

	pSetDetectorCoolingMode = (PSetDetectorCoolingMode)GetProcAddress(hDllBaseAddress, "SetDetectorCoolingMode");
	if (!pSetDetectorCoolingMode) OutputDebugString(_T("Failed to load DLL function SetDetectorCoolingMode\n"));

	pResetSpectrometerInterlock = (PResetSpectrometerInterlock)GetProcAddress(hDllBaseAddress, "ResetSpectrometerInterlock");
	if (!pResetSpectrometerInterlock) OutputDebugString(_T("Failed to load DLL function ResetSpectrometerInterlock\n"));

	pStartSpectrumMeasurement = (PStartSpectrumMeasurement)GetProcAddress(hDllBaseAddress, "StartSpectrumMeasurement");
	if (!pStartSpectrumMeasurement) OutputDebugString(_T("Failed to load DLL function StartSpectrumMeasurement\n"));

	pStartSpectrumLifeTimeMeasurement = (PStartSpectrumLifeTimeMeasurement)GetProcAddress(hDllBaseAddress, "StartSpectrumLifeTimeMeasurement");
	if (!pStartSpectrumLifeTimeMeasurement) OutputDebugString(_T("Failed to load DLL function StartSpectrumLifeTimeMeasurement\n"));

	pStartSpectrumCounterMeasurement = (PStartSpectrumCounterMeasurement)GetProcAddress(hDllBaseAddress, "StartSpectrumCounterMeasurement");
	if (!pStartSpectrumCounterMeasurement) OutputDebugString(_T("Failed to load DLL function StartSpectrumCounterMeasurement\n"));

	pStopSpectrumMeasurement = (PStopSpectrumMeasurement)GetProcAddress(hDllBaseAddress, "StopSpectrumMeasurement");
	if (!pStopSpectrumMeasurement) OutputDebugString(_T("Failed to load DLL function StopSpectrumMeasurement\n"));

	pGetSpectrumMeasureState = (PGetSpectrumMeasureState)GetProcAddress(hDllBaseAddress, "GetSpectrumMeasureState");
	if (!pGetSpectrumMeasureState) OutputDebugString(_T("Failed to load DLL function GetSpectrumMeasureState\n"));

	pGetSpectrumMeasureStateEx = (PGetSpectrumMeasureStateEx)GetProcAddress(hDllBaseAddress, "GetSpectrumMeasureStateEx");
	if (!pGetSpectrumMeasureStateEx) OutputDebugString(_T("Failed to load DLL function GetSpectrumMeasureStateEx\n"));

	pReadSpectrum = (PReadSpectrum)GetProcAddress(hDllBaseAddress, "ReadSpectrum");
	if (!pReadSpectrum) OutputDebugString(_T("Failed to load DLL function ReadSpectrum\n"));

	pGetSpectrometerConfiguration = (PGetSpectrometerConfiguration)GetProcAddress(hDllBaseAddress, "GetSpectrometerConfiguration");
	if (!pGetSpectrometerConfiguration) OutputDebugString(_T("Failed to load DLL function GetSpectrometerConfiguration\n"));

	pGetSpectrometerConfigurationEx = (PGetSpectrometerConfigurationEx)GetProcAddress(hDllBaseAddress, "GetSpectrometerConfigurationEx");
	if (!pGetSpectrometerConfigurationEx) OutputDebugString(_T("Failed to load DLL function GetSpectrometerConfigurationEx\n"));

	pSetSpectrometerConfiguration = (PSetSpectrometerConfiguration)GetProcAddress(hDllBaseAddress, "SetSpectrometerConfiguration");
	if (!pSetSpectrometerConfiguration) OutputDebugString(_T("Failed to load DLL function SetSpectrometerConfiguration\n"));

	pSetActiveDetectors = (PSetActiveDetectors)GetProcAddress(hDllBaseAddress, "SetActiveDetectors");
	if (!pSetActiveDetectors) OutputDebugString(_T("Failed to load DLL function SetActiveDetectors\n"));

	pGetActiveDetectors = (PGetActiveDetectors)GetProcAddress(hDllBaseAddress, "GetActiveDetectors");
	if (!pGetActiveDetectors)OutputDebugString(_T("Failed to load DLL function GetActiveDetectors\n"));

	pGetAvailableDetectors = (PGetAvailableDetectors)GetProcAddress(hDllBaseAddress, "GetAvailableDetectors");
	if (!pGetAvailableDetectors) OutputDebugString(_T("Failed to load DLL function GetAvailableDetectors\n"));

	pGetAvailableWDSDetectors = (PGetAvailableWDSDetectors)GetProcAddress(hDllBaseAddress, "GetAvailableWDSDetectors");
	if (!pGetAvailableWDSDetectors) OutputDebugString(_T("Failed to load DLL function GetAvailableWDSDetectors\n"));

	pGetHardwareConfiguration = (PGetHardwareConfiguration)GetProcAddress(hDllBaseAddress, "GetHardwareConfiguration");
	if (!pGetHardwareConfiguration) OutputDebugString(_T("Failed to load DLL function GetHardwareConfiguration\n"));

	pCalibrateSpectrometer = (PCalibrateSpectrometer)GetProcAddress(hDllBaseAddress, "CalibrateSpectrometer");
	if (!pCalibrateSpectrometer) OutputDebugString(_T("Failed to load DLL function CalibrateSpectrometer\n"));

	pGetSpectrometerParam = (PGetSpectrometerParam)GetProcAddress(hDllBaseAddress, "GetSpectrometerParam");
	if (!pGetSpectrometerParam) OutputDebugString(_T("Failed to load DLL function GetSpectrometerParam\n"));

	pGetSpectrometerCount = (PGetSpectrometerCount)GetProcAddress(hDllBaseAddress, "GetSpectrometerCount");
	if (!pGetSpectrometerCount) OutputDebugString(_T("Failed to load DLL function GetSpectrometerCount\n"));

	pGetSpectrometerRanges = (PGetSpectrometerRanges)GetProcAddress(hDllBaseAddress, "GetSpectrometerRanges");
	if (!pGetSpectrometerRanges) OutputDebugString(_T("Failed to load DLL function GetSpectrometerRanges\n"));

	pGetSpectrometerParams = (PGetSpectrometerParams)GetProcAddress(hDllBaseAddress, "GetSpectrometerParams");
	if (!pGetSpectrometerParams) OutputDebugString(_T("Failed to load DLL function GetSpectrometerParams\n"));

	pGetSpectrum = (PGetSpectrum)GetProcAddress(hDllBaseAddress, "GetSpectrum");
	if (!pGetSpectrum) OutputDebugString(_T("Failed to load DLL function GetSpectrum\n"));

	pQuantifySpectrum = (PQuantifySpectrum)GetProcAddress(hDllBaseAddress, "QuantifySpectrum");
	if (!pQuantifySpectrum) OutputDebugString(_T("Failed to load DLL function QuantifySpectrum\n"));

	pSendRCLCommand = (PSendRCLCommand)GetProcAddress(hDllBaseAddress, "SendRCLCommand");
	if (!pSendRCLCommand) OutputDebugString(_T("Failed to load DLL funtion SendRCLCommand\n"));

	pSendRCLCommandOnly = (PSendRCLCommandOnly)GetProcAddress(hDllBaseAddress, "SendRCLCommandOnly");
	if (!pSendRCLCommandOnly) OutputDebugString(_T("Failed to load DLL function SendRCLCommandOnly\n"));

	pReceiveRCLAnswer = (PReceiveRCLAnswer)GetProcAddress(hDllBaseAddress, "ReceiveRCLAnswer");
	if (!pReceiveRCLAnswer) OutputDebugString(_T("Failed to load DLL function ReceiveRCLAnswer\n"));

	pLockSpectrometer = (PLockSpectrometer)GetProcAddress(hDllBaseAddress, "LockSpectrometer");
	if (!pLockSpectrometer) OutputDebugString(_T("Failed to load DLL function LockSpectrometer\n"));

	pUnlockSpectrometer = (PUnlockSpectrometer)GetProcAddress(hDllBaseAddress, "UnlockSpectrometer");
	if (!pUnlockSpectrometer) OutputDebugString(_T("Failed to load DLL function UnlockSpectrometer\n"));

	pLoadSpectrum = (PLoadSpectrum)GetProcAddress(hDllBaseAddress, "LoadSpectrum");
	if (!pLoadSpectrum) OutputDebugString(_T("Failed to load DLL function LoadSpectrum\n"));

	pPutSpectrum = (PPutSpectrum)GetProcAddress(hDllBaseAddress, "PutSpectrum");
	if (!pPutSpectrum) OutputDebugString(_T("Failed to load DLL function PutSpectrum\n"));

	pSaveSpectrum = (PSaveSpectrum)GetProcAddress(hDllBaseAddress, "SaveSpectrum");
	if (!pSaveSpectrum) OutputDebugString(_T("Failed to load DLL function SaveSpectrum\n"));

	pCreateSpectrum = (PCreateSpectrum)GetProcAddress(hDllBaseAddress, "CreateSpectrum");
	if (!pCreateSpectrum) OutputDebugString(_T("Failed to load DLL function CreateSpectrum\n"));

	pGetCorrectedSpectrum = (PGetCorrectedSpectrum)GetProcAddress(hDllBaseAddress, "GetCorrectedSpectrum");
	if (!pGetCorrectedSpectrum) OutputDebugString(_T("Failed to load DLL function GetCorrectedSpectrum\n"));

	pShowSpectrum = (PShowSpectrum)GetProcAddress(hDllBaseAddress, "ShowSpectrum");
	if (!pShowSpectrum) OutputDebugString(_T("Failed to load DLL function ShowSpectrum\n"));

	pDeleteSpectrum = (PDeleteSpectrum)GetProcAddress(hDllBaseAddress, "DeleteSpectrum");
	if (!pDeleteSpectrum) OutputDebugString(_T("Failed to load DLL function DeleteSpectrum\n"));

	pGetSpectrumGraphic = (PGetSpectrumGraphic)GetProcAddress(hDllBaseAddress, "GetSpectrumGraphic");
	if (!pGetSpectrumGraphic) OutputDebugString(_T("Failed to load DLL function GetSpectrumGraphic\n"));

	pGetHardwareProfiles = (PGetHardwareProfiles)GetProcAddress(hDllBaseAddress, "GetHardwareProfiles");
	if (!pGetHardwareProfiles) OutputDebugString(_T("Failed to load DLL function GetHardwareProfiles\n"));

	pSetHardwareProfile = (PSetHardwareProfile)GetProcAddress(hDllBaseAddress, "SetHardwareProfile");
	if (!pSetHardwareProfile) OutputDebugString(_T("Failed to load DLL function SetHardwareProfile\n"));

	pGetQuantificationMethods = (PGetQuantificationMethods)GetProcAddress(hDllBaseAddress, "GetQuantificationMethods");
	if (!pGetQuantificationMethods) OutputDebugString(_T("Failed to load DLL function GetQuantificationMethods\n"));

	pGetQuantificationMethodElements = (PGetQuantificationMethodElements)GetProcAddress(hDllBaseAddress, "GetQuantificationMethodElements");
	if (!pGetQuantificationMethodElements) OutputDebugString(_T("Failed to load DLL function GetQuantificationMethodElements\n"));

	pEditQuantificationMethod = (PEditQuantificationMethod)GetProcAddress(hDllBaseAddress, "EditQuantificationMethod");
	if (!pEditQuantificationMethod) OutputDebugString(_T("Failed to load DLL function EditQuantificationMethod\n"));

	pCopyQuantificationMethod = (PCopyQuantificationMethod)GetProcAddress(hDllBaseAddress, "CopyQuantificationMethod");
	if (!pCopyQuantificationMethod) OutputDebugString(_T("Failed to load DLL function CopyQuantificationMethod\n"));

	pGetRegionForElement = (PGetRegionForElement)GetProcAddress(hDllBaseAddress, "GetRegionForElement");
	if (!pGetRegionForElement) OutputDebugString(_T("Failed to load DLL function GetRegionForElement\n"));

	pXRayTubeSetConfiguration = (PXRayTubeSetConfiguration)GetProcAddress(hDllBaseAddress, "XRayTubeSetConfiguration");
	if (!pXRayTubeSetConfiguration) OutputDebugString(_T("Failed to load DLL function XRayTubeSetConfiguration\n"));

	pXRayTubeGetState = (PXRayTubeGetState)GetProcAddress(hDllBaseAddress, "XRayTubeGetState");
	if (!pXRayTubeGetState) OutputDebugString(_T("Failed to load DLL function XRayTubeGetState\n"));

	pXRayTubeOpenShutter = (PXRayTubeOpenShutter)GetProcAddress(hDllBaseAddress, "XRayTubeOpenShutter");
	if (!pXRayTubeOpenShutter) OutputDebugString(_T("Failed to load DLL function XRayTubeOpenShutter\n"));

	pXRayTubeCloseShutter = (PXRayTubeCloseShutter)GetProcAddress(hDllBaseAddress, "XRayTubeCloseShutter");
	if (!pXRayTubeCloseShutter) OutputDebugString(_T("Failed to load DLL function XRayTubeCloseShutter\n"));

	pXRayTubeHVOn = (PXRayTubeHVOn)GetProcAddress(hDllBaseAddress, "XRayTubeHVOn");
	if (!pXRayTubeHVOn) OutputDebugString(_T("Failed to load DLL function XRayTubeHVOn\n"));
	
	pXRaySetActiveTube = (PXRaySetActiveTube)GetProcAddress(hDllBaseAddress, "XRaySetActiveTube");
	if (!pXRaySetActiveTube) OutputDebugString(_T("Failed to load DLL function XRaySetActiveTube\n"));
	
	pXRayGetActiveTube = (PXRayGetActiveTube)GetProcAddress(hDllBaseAddress, "XRayGetActiveTube");
	if (!pXRayGetActiveTube) OutputDebugString(_T("Failed to load DLL function XRayGetActiveTube\n"));

	pSetImageExportParameter = (PSetImageExportParameter)GetProcAddress(hDllBaseAddress, "SetImageExportParameter");
	if (!pSetImageExportParameter) OutputDebugString(_T("Failed to load DLL function SetImageExportParameter\n"));

	pHyMapStop = (PHyMapStop)GetProcAddress(hDllBaseAddress, "HyMapStop");
	if (!pHyMapStop) OutputDebugString(_T("Failed to load DLL function HyMapStop\n"));

	pHyMapClearDatabase = (PHyMapClearDatabase)GetProcAddress(hDllBaseAddress, "HyMapClearDatabase");
	if (!pHyMapClearDatabase) OutputDebugString(_T("Failed to load DLL function HyMapClearDatabase\n"));

	pHyMapGetState = (PHyMapGetState)GetProcAddress(hDllBaseAddress, "HyMapGetState");
	if (!pHyMapGetState) OutputDebugString(_T("Failed to load DLL function HyMapGetState\n"));

	pHyMapGetStateEx = (PHyMapGetStateEx)GetProcAddress(hDllBaseAddress, "HyMapGetStateEx");
	if (!pHyMapGetStateEx) OutputDebugString(_T("Failed to load DLL function HyMapGetStateEx\n"));

	pHyMapGetXYSpectrum = (PHyMapGetXYSpectrum)GetProcAddress(hDllBaseAddress, "HyMapGetXYSpectrum");
	if (!pHyMapGetXYSpectrum) OutputDebugString(_T("Failed to load DLL function HyMapGetXYSpectrum\n"));

	pHyMapGetLineSpectra = (PHyMapGetLineSpectra)GetProcAddress(hDllBaseAddress, "HyMapGetLineSpectra");
	if (!pHyMapGetLineSpectra) OutputDebugString(_T("Failed to load DLL function HyMapGetLineSpectra\n"));

	pHyMapQuantifySpectra = (PHyMapQuantifySpectra)GetProcAddress(hDllBaseAddress, "HyMapQuantifySpectra");
	if (!pHyMapQuantifySpectra) OutputDebugString(_T("Failed to load DLL function HyMapQuantifySpectra\n"));

	pHyMapSaveToFile = (PHyMapSaveToFile)GetProcAddress(hDllBaseAddress, "HyMapSaveToFile");
	if (!pHyMapSaveToFile) OutputDebugString(_T("Failed to load DLL function HyMapSaveToFile\n"));

	pHyMapLoadFromFile = (PHyMapLoadFromFile)GetProcAddress(hDllBaseAddress, "HyMapLoadFromFile");
	if (!pHyMapLoadFromFile) OutputDebugString(_T("Failed to load DLL function HyMapLoadFromFile\n"));

	pHyMapGetMaxPixelSpectrum = (PHyMapGetMaxPixelSpectrum)GetProcAddress(hDllBaseAddress, "HyMapGetMaxPixelSpectrum");
	if (!pHyMapGetMaxPixelSpectrum) OutputDebugString(_T("Failed to load DLL function HyMapGetMaxPixelSpectrum\n"));

	pHyMapAutoIdent = (PHyMapAutoIdent)GetProcAddress(hDllBaseAddress, "HyMapAutoIdent");
	if (!pHyMapAutoIdent) OutputDebugString(_T("Failed to load DLL function HyMapAutoIdent\n"));

	pHyMapGetImage = (PHyMapGetImage)GetProcAddress(hDllBaseAddress, "HyMapGetImage");
	if (!pHyMapGetImage) OutputDebugString(_T("Failed to load DLL function HyMapGetImage\n"));

	pHyMapGetElementData = (PHyMapGetElementData)GetProcAddress(hDllBaseAddress, "HyMapGetElementData");
	if (!pHyMapGetElementData) OutputDebugString(_T("Failed to load DLL function HyMapGetElementData\n"));

	pHyMapGetElementImage = (PHyMapGetElementImage)GetProcAddress(hDllBaseAddress, "HyMapGetElementImage");
	if (!pHyMapGetElementImage) OutputDebugString(_T("Failed to load DLL function HyMapGetElementImage\n"));

	pHyMapGetMixedMapImage = (PHyMapGetMixedMapImage)GetProcAddress(hDllBaseAddress, "HyMapGetMixedMapImage");
	if (!pHyMapGetMixedMapImage) OutputDebugString(_T("Failed to load DLL function HyMapGetMixedMapImage\n"));

	pHyMapSaveImage = (PHyMapSaveImage)GetProcAddress(hDllBaseAddress, "HyMapSaveImage");
	if (!pHyMapSaveImage) OutputDebugString(_T("Failed to load DLL function HyMapSaveImage\n"));

	pHyMapSaveElementImage = (PHyMapSaveElementImage)GetProcAddress(hDllBaseAddress, "HyMapSaveElementImage");
	if (!pHyMapSaveElementImage) OutputDebugString(_T("Failed to load DLL function HyMapSaveElementImage\n"));

	pHyMapSaveMixedMapImage = (PHyMapSaveMixedMapImage)GetProcAddress(hDllBaseAddress, "HyMapSaveMixedMapImage");
	if (!pHyMapSaveMixedMapImage) OutputDebugString(_T("Failed to load DLL function HyMapSaveMixedMapImage\n"));

	return true;
}

// Converts Int-Value to String-Value
std::string IntToString(int number)
{
	std::ostringstream oss;
	oss << number;
	return oss.str();
}

// Converts Double-Value to String-Value
std::string DoubleToString(double number)
{
	std::ostringstream oss;
	oss.precision(4);
	oss << number;
	return oss.str();
}

// Set active language for interface, 'ge' for german, any other for english
__int32  SetLanguage(char* Language)
{
	if (pSetLanguage)
		return pSetLanguage(Language);
	else return -1;
}

// Query all known servers for which can be used by client program
__int32 QueryServers(char* pServerList, __int32 BufSize)
{
	if (pQueryServers)
		return pQueryServers(pServerList, BufSize);
	else return -1;
}

// Query all running client programs for connected servers
__int32 QueryUser(char* pServer, char* pClientBuf, __int32 BufSize)
{
	if (pQueryUser)
		return pQueryUser(pServer, pClientBuf, BufSize);
	else return -1;
}

// Start Quantax program and login automatically
// Password		: Password of user with UserName
// GUI			: Whether to start the user interface or not
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 OpenClient(char* pServer, char* pUser, char* pPassword, bool StartNew, bool GUI, unsigned __int32& CID)
{
	if (pOpenClient)
		return pOpenClient(pServer, pUser, pPassword, StartNew, GUI, CID);
	else return -1;
}


__int32 OpenClientEx(char* pServer, char* pUser, char* pPassword, const TOpenClientOptions& Options, unsigned __int32& CID)
{
	if (pOpenClientEx)
		return pOpenClientEx(pServer, pUser, pPassword, Options, CID);
	else return -1;
}

__int32 OpenClientTCP(char* pServer, char* pUser, char* pPassword, char* pHost, WORD Port, const TOpenClientOptions Options, unsigned __int32& CID)
{
	if (pOpenClientTCP)
		return pOpenClientTCP(pServer, pUser, pPassword, pHost, Port, Options, CID);
	else return -1;
}

// query some information about a specific connection
__int32 QueryInfo(unsigned __int32 CID, char* pInfo, __int32 BufSize)
{
	if (pQueryInfo)
		return pQueryInfo(CID, pInfo, BufSize);
	else return -1;
}

// Close current connection
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 CloseConnection(unsigned __int32 CID)
{
	if (pCloseConnection)
		return pCloseConnection(CID);
	else return -1;
}

// Stop Quantax
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 CloseClient(unsigned __int32 CID)
{
	if (pCloseClient)
		return pCloseClient(CID);
	else return -1;
}

// returns description string for error values
__int32 GetDebugErrorString(unsigned int CID, int aError, char* pErrorStr, int& BufSize)
{
	if (pGetDebugErrorString)
		return pGetDebugErrorString(CID, aError, pErrorStr, BufSize);
	else return -1;
}

// writes description string for error values to log
__int32 WriteDebugErrorStringToLog(unsigned int CID, int aError)
{
	if (pWriteDebugErrorStringToLog)
		return pWriteDebugErrorStringToLog(CID, aError);
	else return -1;
}

// Is a specific client connection ok?
__int32  CheckConnection(unsigned __int32 CID)
{
	if (pCheckConnection)
		return pCheckConnection(CID);
	else return -1;
}

// Devices		: bit combination of spectrometers to combine
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 CombineSpectrometer(unsigned __int32 CID, __int32 Devices)
{
	if (pCombineSpectrometer)
		return pCombineSpectrometer(CID, Devices);
	else return -1;
}

__int32 GetSpectrometerStatus(unsigned int CID, int SPU, TRTSpectrometerStatus& Status)
{
	if (pGetSpectrometerStatus)
		return pGetSpectrometerStatus(CID, SPU, Status);
	else return -1;
}
__int32 SetDetectorCoolingMode(unsigned int CID, int SPU, int Det, int aCoolingMode)
{
	if (pSetDetectorCoolingMode)
		return pSetDetectorCoolingMode(CID, SPU, Det, aCoolingMode);
	else return -1;
}
__int32 ResetSpectrometerInterlock(unsigned int CID, int SPU)
{
	if (pResetSpectrometerInterlock)
		return pResetSpectrometerInterlock(CID, SPU);
	else return -1;
}

// Device		: Number of spectrometer ( 1 in most cases )
// RealTime		: Measure time in ms ( 0 means endless measurement )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 StartSpectrumMeasurement(unsigned __int32 CID, __int32 Device, unsigned __int32 RealTime)
{
	if (pStartSpectrumMeasurement)
		return pStartSpectrumMeasurement(CID, Device, RealTime);
	else return -1;
}

// Device		: Number of spectrometer ( 1 in most cases )
// LifeTime		: Life time in ms ( > 0 )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 StartSpectrumLifeTimeMeasurement(unsigned __int32 CID, __int32 Device, unsigned __int32 LifeTime)
{
	if (pStartSpectrumLifeTimeMeasurement)
		return pStartSpectrumLifeTimeMeasurement(CID, Device, LifeTime);
	else return -1;
}

// Device       : Number of spectrometer ( 1 in most cases )
// StartEnergy,
// EndEnergy	: Spectrum region borders for counter measurement (in keV)
// Counts		: Counter value for automatic measurement stop 
// Result       : Function call sucessful or not ( 0 = success, otherwise error )
__int32 StartSpectrumCounterMeasurement(unsigned __int32 CID, __int32 SPU, double StartEnergy, double EndEnergy, unsigned __int32 Counts)
{
	if (pStartSpectrumCounterMeasurement)
		return pStartSpectrumCounterMeasurement(CID, SPU, StartEnergy, EndEnergy, Counts);
	else return -1;
}

// Device		: Number of spectrometer ( 1 in most cases )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 StopSpectrumMeasurement(unsigned __int32 CID, __int32 Device)
{
	if (pStopSpectrumMeasurement)
		return pStopSpectrumMeasurement(CID, Device);
	else return -1;
}


// Read some values about current aquisition
// Device		: Number of spectrometer ( 1 in most cases )
// Running		: Aquisition active or not
// State		: State of aquisition in % ( 100 % means ready )
// PulseRate
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 GetSpectrumMeasureState(unsigned __int32 CID, __int32 Device, bool& Running, double& State, double& PulseRate)
{
	if (pGetSpectrumMeasureState)
		return pGetSpectrumMeasureState(CID, Device, Running, State, PulseRate);
	else return -1;
}

// Device		: Number of spectrometer ( 1 in most cases )
// Running		: Aquisition active or not
// State        : State of aquisition in % ( 100 % means ready )
// PulseRate	: current input pulse rate in cps
// RealTime		: current measure time in ms
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 GetSpectrumMeasureStateEx(unsigned __int32 CID, __int32 Device, bool& Running, double& State, double& PulseRate, __int32& RealTime)
{
	if (pGetSpectrumMeasureStateEx)
		return pGetSpectrumMeasureStateEx(CID, Device, Running, State, PulseRate, RealTime);
	else return -1;
}

// Read current spectrum from spectrometer to buffer
// Device		: Number of spectrometer ( 1 in most cases )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 ReadSpectrum(unsigned __int32 CID, __int32 Device)
{
	if (pReadSpectrum)
		return pReadSpectrum(CID, Device);
	else return -1;
}

__int32 GetSpectrometerConfiguration(unsigned __int32 CID, __int32 SPU, unsigned __int32& MaxEnergy, unsigned __int32& PulseThroughput)
{
	if (pGetSpectrometerConfiguration)
		return pGetSpectrometerConfiguration(CID, SPU, MaxEnergy, PulseThroughput);
	else return -1;
}

// Read current spectrometer configuration for a given detector
__int32 GetSpectrometerConfigurationEx(unsigned int CID, int SPU, int Det, unsigned int& MaxEnergyIndex, unsigned int& PulseThroughputIndex)
{
	if (pGetSpectrometerConfigurationEx)
		return pGetSpectrometerConfigurationEx(CID, SPU, Det, MaxEnergyIndex, PulseThroughputIndex);
	else return -1;
}
__int32 SetSpectrometerConfiguration(unsigned int CID, int SPU, int Det, const unsigned int MaxEnergyIndex, const unsigned int PulseThroughputIndex)
{
	if (pSetSpectrometerConfiguration)
		return pSetSpectrometerConfiguration(CID, SPU, Det, MaxEnergyIndex, PulseThroughputIndex);
	else return -1;
}
// Detectors : Active Detectors as bitmask (1 shl 0, etc.)
__int32 SetActiveDetectors(unsigned int CID, int SPU, const unsigned int Detectors)
{
	if (pSetActiveDetectors)
		return pSetActiveDetectors(CID, SPU, Detectors);
	else return -1;
}
// Detectors : Active Detectors as bitmask (1 shl 0, etc.)
__int32 GetActiveDetectors(unsigned int CID, int SPU, unsigned int& Detectors)
{
	if (pGetActiveDetectors)
		return GetActiveDetectors(CID, SPU, Detectors);
	else return -1;
}
// Detectors : Available Detectors as bitmask (1 shl 0, etc.)
__int32 GetAvailableDetectors(unsigned int CID, int SPU, unsigned int& Detectors)
{
	if (pGetAvailableDetectors)
		return pGetAvailableDetectors(CID, SPU, Detectors);
	else return -1;
}
// Detectors : Available WDSDetectors as bitmask (1 shl 0, etc.)
__int32 GetAvailableWDSDetectors(unsigned int CID, int SPU, unsigned int& Detectors)
{
	if (pGetAvailableWDSDetectors)
		return pGetAvailableWDSDetectors(CID, SPU, Detectors);
	else return -1;
}

__int32 GetHardwareConfiguration(unsigned int CID, TRTHardwareConfiguration& aHardwareConfiguration)
{
	if (pGetHardwareConfiguration)
		return pGetHardwareConfiguration(CID, aHardwareConfiguration);
	else return -1;
}


// Device		: Number of spectrometer ( 1 in most cases )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 CalibrateSpectrometer(unsigned __int32 CID, __int32 Device, bool ShowProgress, PRTCalibSettings Settings, PRTCalibResults Results)
{
	if (pCalibrateSpectrometer)
		return pCalibrateSpectrometer(CID, Device, ShowProgress, Settings, Results);
	else return -1;
}

// Device		: Number of spectrometer ( 1 in most cases )
// ParamName	: Name of the parameter to read
//                 Current implemented names: 'MaxEnergy', 'PulseThroughput', 'DetectorTemperature' as 'Integer' or 'Double'
// ParamType	: Type of the parameter to read (Byte,Boolean,Word,Integer,Double,Memory)
// Buffer		: Pointer to variable of that type
// BufSize		: if ParamType is Memory than BufSize if size of the memory block described by 'Buffer'
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 GetSpectrometerParam(unsigned __int32 CID, __int32 Device, char* ParamName, char* ParamType, void* Buffer, __int32 BufSize)
{
	if (pGetSpectrometerParam)
		return pGetSpectrometerParam(CID, Device, ParamName, ParamType, Buffer, BufSize);
	else return -1;
}

// Reads the amount of available spectrometers
__int32 GetSpectrometerCount(unsigned int CID, int& Value)
{
	if (pGetSpectrometerCount)
		return pGetSpectrometerCount(CID, Value);
	else return -1;
}

// Gets SpectrometerRanges (Pulserate and EnergyRange)
// MaxEnergy
// PulseThroughPut
// EnergyIndexCount
// PulseIndexCount
__int32 GetSpectrometerRanges(unsigned int CID, int SPU, int Det, TRTDetectorRanges& aDetectorSettings)
{
	if (pGetSpectrometerRanges)
		return pGetSpectrometerRanges(CID, SPU, Det, aDetectorSettings);
	else return -1;
}

// Read full parameter block of current spectrometer params (needed to create full Bruker spectrum)
__int32 GetSpectrometerParams(unsigned __int32 CID, __int32 SPU, void* Buffer, __int32& BufSize)
{
	if (pGetSpectrometerParams)
		return pGetSpectrometerParams(CID, SPU, Buffer, BufSize);
	else return -1;
}

// Buffer		: Buffer index ( 0 for loaded spectrum buffer, > 0 for spectrometer buffers )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 GetSpectrum(unsigned __int32 CID, __int32 Buffer, PRTSpectrumHeaderRec pSpectrumBuf, __int32 BufSize)
{
	if (pGetSpectrum)
		return pGetSpectrum(CID, Buffer, pSpectrumBuf, BufSize);
	else return -1;
}

// Device		: Number of spectrometer ( 1 in most cases )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 QuantifySpectrum(unsigned __int32 CID, __int32 Buffer, char* pMethodName, char* pParams, char* pResultBuf, __int32 ResultBufSize)
{
	if (pQuantifySpectrum)
		return pQuantifySpectrum(CID, Buffer, pMethodName, pParams, pResultBuf, ResultBufSize);
	else return -1;
}

// Sends a RCL 2.2 command to spectrometer and returns the answer( see RCL 2.2 description of commands )
// Device		: Number of spectrometer ( 1 in most cases )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 SendRCLCommand(unsigned __int32 CID, __int32 Device, char* pCommand, char* pAnswer, __int32 AnswerBufSize)
{
	if (pSendRCLCommand)
		return pSendRCLCommand(CID, Device, pCommand, pAnswer, AnswerBufSize);
	else return -1;
}

// Sends a RCL 2.2 command to spectrometer, does not wait for answer ( see RCL 2.2 description of commands )
__int32 SendRCLCommandOnly(unsigned __int32 CID, __int32 Device, char* Command)
{
	if (pSendRCLCommandOnly)
		return pSendRCLCommandOnly(CID, Device, Command);
	else return -1;
}

// Receives the answer of the above function
__int32 ReceiveRCLAnswer(unsigned __int32 CID, __int32 Device, char* Answer, __int32 AnswerBufSize)
{
	if (pReceiveRCLAnswer)
		return pReceiveRCLAnswer(CID, Device, Answer, AnswerBufSize);
	else return -1;
}

// Interupts QM100's communication to specified device until 'UnlockSpectrometer' is called
__int32 LockSpectrometer(unsigned __int32 CID, __int32 Device)
{
	if (pLockSpectrometer)
		return pLockSpectrometer(CID, Device);
	else return -1;
}

__int32 UnlockSpectrometer(unsigned __int32 CID, __int32 Device)
{
	if (pUnlockSpectrometer)
		return pUnlockSpectrometer(CID, Device);
	else return -1;
}

// Load spectrum from file to buffer
// pFilename	: Complete filename for spectrum ( normally with *.spx extension )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 LoadSpectrum(unsigned __int32 CID, char* pFileName)
{
	if (pLoadSpectrum)
		return pLoadSpectrum(CID, pFileName);
	else return -1;
}

// Send spectrum back to 'loaded' buffer	
// Spectrum		: Bruker spectrum buffer
// BufferSize	: size of spectrum buffer
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
// Remarks		: if one wants to use that function one has to build a complete Bruker spectrum with
//                functions 'GetSpectrum', 'GetSpectrometerParams' and 'CreateSpectrum'
__int32 PutSpectrum(unsigned __int32 CID, void* Spectrum, __int32 BufSize)
{
	if (pPutSpectrum)
		return pPutSpectrum(CID, Spectrum, BufSize);
	else return -1;
}

// Save spectrum buffer to file	
// pFilename	: Complete filename for spectrum ( normally with *.spx extension )
// Result		: Function call sucessful or not ( 0 = success, otherwise error )
__int32 SaveSpectrum(unsigned __int32 CID, __int32 Buffer, char* pFileName)
{
	if (pSaveSpectrum)
		return pSaveSpectrum(CID, Buffer, pFileName);
	else return -1;
}

// Create a complete Bruker spectrum from
__int32 CreateSpectrum(char* SpectrometerParams, PRTSpectrumHeaderRec SpectrumData, char* ResultData, __int32& ResultSize)
{
	if (pCreateSpectrum)
		return pCreateSpectrum(SpectrometerParams, SpectrumData, ResultData, ResultSize);
	else return -1;
}

__int32 GetCorrectedSpectrum(char* SpectrometerParams, PRTSpectrumHeaderRec Spectrum, double* ResultData)
{
	if (pGetCorrectedSpectrum)
		return pGetCorrectedSpectrum(SpectrometerParams, Spectrum, ResultData);
	else return -1;
}

__int32 ShowSpectrum(unsigned __int32 CID, __int32 Buffer, char* Name)
{
	if (pShowSpectrum)
		return pShowSpectrum(CID, Buffer, Name);
	else return -1;
}

__int32 DeleteSpectrum(unsigned __int32 CID, char* aName)
{
	if (pDeleteSpectrum)
		return pDeleteSpectrum(CID, aName);
	else return -1;
}

// Buffer         : Buffer index ( 0 for loaded spectrum buffer, > 0 for spectrometer buffers )
// Width,
// Height         : Graphic dimension
// Format         : bmp, png, jpeg, tif
// ResultBuf      : should be able to save the whole image
// ResultBufSize  : input is maximum, output is really used
__int32 GetSpectrumGraphic(unsigned __int32 CID, int Buffer, int Width, int Height, char* Format, void* ResultBuf, unsigned int& ResultBufSize)
{
	if (pGetSpectrumGraphic)
		return pGetSpectrumGraphic(CID, Buffer, Width, Height, Format, ResultBuf, ResultBufSize);
	else return -1;
}

// Get a list of avaliable hardware profiles from client
__int32 GetHardwareProfiles(unsigned __int32 CID, char* pProfiles, __int32 BufSize)
{
	if (pGetHardwareProfiles)
		return pGetHardwareProfiles(CID, pProfiles, BufSize);
	else return -1;
}

// Set a specific hardware profile
__int32 SetHardwareProfile(unsigned __int32 CID, char* pProfile)
{
	if (pSetHardwareProfile)
		return pSetHardwareProfile(CID, pProfile);
	else return -1;
}

// Get a list of avaliable quantification methods
__int32 GetQuantificationMethods(unsigned __int32 CID, bool AutomaticOnly, char* pMethods, __int32 BufSize)
{
	if (pGetQuantificationMethods)
		return pGetQuantificationMethods(CID, AutomaticOnly, pMethods, BufSize);
	else return -1;
}

// Get a list of predefined elements from a given quant method
__int32 GetQuantificationMethodElements(unsigned __int32 CID, char* MethodName, char* ElementBuffer, __int32 BufSize)
{
	if (pGetQuantificationMethodElements)
		return pGetQuantificationMethodElements(CID, MethodName, ElementBuffer, BufSize);
	else return -1;
}

// Call method editor for a given quant method
__int32 EditQuantificationMethod(unsigned __int32 CID, char* MethodName)
{
	if (pEditQuantificationMethod)
		return pEditQuantificationMethod(CID, MethodName);
	else return -1;
}

// Loads a method and saves it again. purpose: rename, conversion from mtd into mtdx
__int32 CopyQuantificationMethod(unsigned int CID, char* MethodName, char* TargetName, bool ToProfile)
{
	if (pCopyQuantificationMethod)
		return pCopyQuantificationMethod(CID, MethodName, TargetName, ToProfile);
	else return -1;
}

// Get a channel region for desired element and X ray line
__int32 GetRegionForElement(unsigned __int32 CID, __int32 Buffer, char* Params, char* ResultBuf, __int32 ResultBufSize)
{
	if (pGetRegionForElement)
		return pGetRegionForElement(CID, Buffer, Params, ResultBuf, ResultBufSize);
	else return -1;
}

// HighVoltage : tube voltate [Volt]
// Current     : tube current [µA]
// FilterIndex : index of selected filter
__int32 XRayTubeSetConfiguration(unsigned int CID, int Tube, unsigned int HighVoltage, unsigned int Current, unsigned int FilterIndex)
{
	if (pXRayTubeSetConfiguration)
		return pXRayTubeSetConfiguration(CID, Tube, HighVoltage, Current, FilterIndex);
	else return -1;
}

// HighVoltage : tube voltate [Volt]
// Current     : tube current [µA]
// FilterIndex : index of selected filter
__int32 XRayTubeGetState(unsigned int CID, int Tube, unsigned int& HighVoltage, unsigned int& Current, unsigned int& FilterIndex, bool& ShutterOpen)
{
	if (pXRayTubeGetState)
		return pXRayTubeGetState(CID, Tube, HighVoltage, Current, FilterIndex, ShutterOpen);
	else return -1;
}

__int32 XRayTubeOpenShutter(unsigned int CID, int Tube)
{
	if (pXRayTubeOpenShutter)
		return pXRayTubeOpenShutter(CID, Tube);
	else return -1;
}

__int32 XRayTubeCloseShutter(unsigned int CID, int Tube)
{
	if (pXRayTubeCloseShutter)
		return pXRayTubeCloseShutter(CID, Tube);
	else return -1;
}

__int32 XRaySetActiveTube(unsigned int CID, int Tube)
{
	if (pXRaySetActiveTube)
		return pXRaySetActiveTube(CID, Tube);
	else return -1;
}

__int32 XRayGetActiveTube(unsigned int CID, int& Tube)
{
	if (pXRayGetActiveTube)
		return pXRayGetActiveTube(CID, Tube);
	else return -1;
}

__int32 XRayTubeHVOn(unsigned int CID, int Tube, int DestHV, int DestCurrent, bool HVOn)
{
	if (pXRayTubeHVOn)
		return pXRayTubeHVOn(CID, Tube, DestHV, DestCurrent, HVOn);
	else return -1;
}
__int32 SetImageExportParameter(unsigned int CID, int ExportImageWidth, bool ExportWithOverlay)
{
	if (pSetImageExportParameter)
		return pSetImageExportParameter(CID, ExportImageWidth, ExportWithOverlay);
	else return -1;
}

__int32 HyMapStop(unsigned __int32 CID, bool WaitForFrameEnd)
{
	if (pHyMapStop)
		return pHyMapStop(CID, WaitForFrameEnd);
	else return -1;
}

__int32 HyMapClearDatabase(unsigned int CID)
{
	if (pHyMapClearDatabase)
		return pHyMapClearDatabase(CID);
	else return -1;
}

__int32 HyMapGetState(unsigned __int32 CID, bool& Running, double& MeasureState)
{
	if (pHyMapGetState)
		return pHyMapGetState(CID, Running, MeasureState);
	else return -1;
}

__int32 HyMapGetStateEx(unsigned __int32 CID, bool& Running, double& MeasureState, __int32& CurrentLine)
{
	if (pHyMapGetStateEx)
		return pHyMapGetStateEx(CID, Running, MeasureState, CurrentLine);
	else return -1;
}

__int32 HyMapGetXYSpectrum(unsigned __int32 CID, __int32 X, __int32 Y, bool Corrected, PRTSpectrumHeaderRec SpectrumBuffer, __int32 BufferSize)
{
	if (pHyMapGetXYSpectrum)
		return pHyMapGetXYSpectrum(CID, X, Y, Corrected, SpectrumBuffer, BufferSize);
	else return -1;
}

// SpectrumBuffer : pointer to array of pointers for spectra, must have space for 'Count' pointers, each with allocated space for a full spectrum
__int32 HyMapGetLineSpectra(unsigned __int32 CID, __int32 X, __int32 Y, __int32 Count, bool Corrected, PPointerArray SpectrumBuffer, __int32& BufferSize)
{
	if (pHyMapGetLineSpectra)
		return pHyMapGetLineSpectra(CID, X, Y, Count, Corrected, SpectrumBuffer, BufferSize);
	else return -1;
}

__int32 HyMapQuantifySpectra(unsigned __int32 CID, PPointArray Points, __int32 PointCount, __int32 Binning, char* MethodName, char* Params, char* ResultBuf, __int32 ResultBufSize)
{
	if (pHyMapQuantifySpectra)
		return pHyMapQuantifySpectra(CID, Points, PointCount, Binning, MethodName, Params, ResultBuf, ResultBufSize);
	else return -1;
}

// aFileName   : file name
__int32 HyMapSaveToFile(unsigned __int32 CID, char* aFileName)
{
	if (pHyMapSaveToFile)
		return pHyMapSaveToFile(CID, aFileName);
	else return -1;
}

// aFileName   : file name
__int32 HyMapLoadFromFile(unsigned _int32 CID, char* aFileName, int& Width, int& Height, int& DetCount, int& ImgCount)
{
	if (pHyMapLoadFromFile)
		return pHyMapLoadFromFile(CID, aFileName, Width, Height, DetCount, ImgCount);
	else return -1;
}

// SpectrumBuffer : pointer to memory, must have space for one full spectrum
// BufferSize     : size of the above buffer
__int32 HyMapGetMaxPixelSpectrum(unsigned int CID, PRTSpectrumHeaderRec SpectrumBuffer, int BufferSize)
{
	if (pHyMapGetMaxPixelSpectrum)
		return pHyMapGetMaxPixelSpectrum(CID, SpectrumBuffer, BufferSize);
	else return -1;
}

// pMethodName    : name of method to be used
// pElementBuffer : buffer to get a list of atomic numbers as result of element identification
// ElementBufSize : size of element buffer
__int32 HyMapAutoIdent(unsigned int CID, char* pMethodName, char* pElementBuffer, int ElementBufSize)
{
	if (pHyMapAutoIdent)
		return pHyMapAutoIdent(CID, pMethodName, pElementBuffer, ElementBufSize);
	else return -1;
}

// Format       : bmp, png, jpeg, tif
// ImgChannel   : the plane to be shown
// Buffer       : should be able to save the whole image
// Buffersize   : input is maximum, output is really used
__int32 HyMapGetImage(unsigned int CID, char* Format, int ImgChannel, void* Buffer, unsigned int& BufferSize)
{
	if (pHyMapGetImage)
		return pHyMapGetImage(CID, Format, ImgChannel, Buffer, BufferSize);
	else return -1;
}

// ElementIndex : the plane to be shown
// Buffer       : should be able to save the whole image
// Buffersize   : input is maximum, output is really used
__int32 HyMapGetElementData(unsigned int CID, int ElementIndex, void* Buffer, unsigned int& BufferSize)
{
	if (pHyMapGetElementData)
		return pHyMapGetElementData(CID, ElementIndex, Buffer, BufferSize);
	else return -1;
}

// Format       : bmp, png, jpeg, tif
// ElementIndex : the plane to be shown
// Buffer       : should be able to save the whole image
// Buffersize   : input is maximum, output is really used
__int32 HyMapGetElementImage(unsigned int CID, char* Format, int ElementIndex, void* Buffer, unsigned int& BufferSize)
{
	if (pHyMapGetElementImage)
		return pHyMapGetElementImage(CID, Format, ElementIndex, Buffer, BufferSize);
	else return -1;
}

// Format       : bmp, png, jpeg, tif
// Buffer       : should be able to save the whole image
// Buffersize   : input is maximum, output is really used
__int32 HyMapGetMixedMapImage(unsigned int CID, char* Format, void* Buffer, unsigned int& BufferSize)
{
	if (pHyMapGetMixedMapImage)
		return pHyMapGetMixedMapImage(CID, Format, Buffer, BufferSize);
	else return -1;
}

// ImgChannel   : the plane to be shown
// aFileName   : file name
__int32 HyMapSaveImage(unsigned int CID, int ImgChannel, char* aFileName)
{
	if (pHyMapSaveImage)
		return pHyMapSaveImage(CID, ImgChannel, aFileName);
	else return -1;
}

// ElementIndex : the plane to be shown
// aFileName   : file name
__int32 HyMapSaveElementImage(unsigned int CID, int ElementIndex, char* aFileName)
{
	if (pHyMapSaveElementImage)
		return pHyMapSaveElementImage(CID, ElementIndex, aFileName);
	else return -1;
}

// aFileName   : file name
__int32 HyMapSaveMixedMapImage(unsigned int CID, char* aFileName)
{
	if (pHyMapSaveMixedMapImage)
		return pHyMapSaveMixedMapImage(CID, aFileName);
	else return -1;
}


