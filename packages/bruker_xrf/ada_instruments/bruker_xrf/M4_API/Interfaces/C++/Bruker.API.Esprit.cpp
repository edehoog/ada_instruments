/*
Bruker.API.Esprit.cpp
Implementation for Bruker Esprit-Interface

Microsoft Visual Studio 2015
*/

#include <windows.h>
#include <stdio.h>
#include "Bruker.API.Esprit.h"

// type definitions for callback functions
typedef __int32 (WINAPI *PImageGetConfiguration)(unsigned __int32 CID, unsigned __int32& Width, unsigned __int32& Height, unsigned __int32& Average, bool& Ch1, bool& Ch2);
typedef __int32 (WINAPI *PImageSetConfiguration)(unsigned __int32 CID, unsigned __int32 Width, unsigned __int32 Height, unsigned __int32 Average, bool Ch1, bool Ch2);
typedef __int32 (WINAPI *PImageSetExternalScan)(unsigned __int32 CID, bool UseExternalScan);
typedef __int32 (WINAPI *PImageAquireImage)(unsigned __int32 CID, __int32 Ch, bool ShowProgress, void* Buffer, __int32& BufSize, PRTImageInfoEx ImgInfo);
typedef __int32 (WINAPI *PImageAquireImageEx)(unsigned __int32 CID, __int32 Ch, void* Buffer, unsigned __int32 Options, __int32& BufSize, PRTImageInfoEx ImgInfo);
typedef __int32 (WINAPI *PImageGetFieldWidth)(unsigned __int32 CID, double& FieldWidth);
typedef __int32 (WINAPI *PImageSetExternalDriftCorrection)(unsigned __int32 CID, double ShiftX, double ShiftY);
typedef __int32 (WINAPI *PImageGetDriftCorrectionActive)(unsigned __int32 CID, bool& Active);
typedef __int32 (WINAPI *PImageGetLatestKnownScanPosition)(unsigned __int32 CID, int& X, int& Y);
typedef __int32 (WINAPI *PImageGetScannedSegmentsCount)(unsigned __int32 CID, __int64& aCount);
typedef __int32 (WINAPI *PImageSetPoint)(unsigned __int32 CID, unsigned __int32 X, unsigned __int32 Y);
typedef __int32 (WINAPI *PStartPointListMeasurement)(unsigned __int32 CID, __int32 SPU, unsigned __int32 SegmentCount, PSegmentList LineSegments, unsigned __int32 RealTime);
typedef __int32 (WINAPI *PGetPointListSpectrum)(unsigned __int32 CID, __int32 Index, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize);
typedef __int32 (WINAPI *PQuantifyPointListSpectrum)(unsigned __int32 CID, __int32 Index, char* MethodName, char* Params, char* ResultBuf, __int32 ResultBufSize, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize);
typedef __int32 (WINAPI *PSavePointListSpectrum)(unsigned __int32 CID, __int32 Buffer, char* FileName);
typedef __int32 (WINAPI *PStartFeatureListMeasurement)(unsigned __int32 CID, __int32 SPU, unsigned __int32 FeatureCount, PFeatureDataList Features, __int16** PixelTimes);
typedef __int32 (WINAPI *PGetFeatureListSpectrum)(unsigned __int32 CID, __int32 Index, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize);
typedef __int32 (WINAPI *PQuantifyFeatureListSpectrum)(unsigned __int32 CID, __int32 Index, char* MethodName, char* Params, char* ResultBuf, __int32 ResultBufSize, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize);
typedef __int32 (WINAPI *PSaveFeatureListSpectrum)(unsigned __int32 CID, __int32 Buffer, char* FileName);
typedef __int32 (WINAPI *PSetSEMData)(unsigned __int32 CID, double Magnification, double HighVoltage, double WorkingDistance);
typedef __int32 (WINAPI *PGetSEMData)(unsigned __int32 CID, double& Magnification, double& HighVoltage, double& WorkingDistance);
typedef __int32 (WINAPI *PSetSEMParameter)(unsigned __int32 CID, char* Params, char* ValueIDs, double* Values);
typedef __int32 (WINAPI *PGetSEMParameter)(unsigned __int32 CID, char* Params, char* ValueIDs, double* Values);
typedef __int32 (WINAPI *PGetSEMBCData)(unsigned __int32 CID, double& Brightness, double& Contrast);
typedef __int32 (WINAPI *PSetSEMBCData)(unsigned __int32 CID, double Brightness, double Contrast);
typedef __int32 (WINAPI *PGetSEMProbeCurrent)(unsigned __int32 CID, double& ProbeCurrent);
typedef __int32 (WINAPI *PSetSEMProbeCurrent)(unsigned __int32 CID, double ProbeCurrent);
typedef __int32 (WINAPI *PGetSEMSpotSize)(unsigned __int32 CID, double& SpotSize);
typedef __int32 (WINAPI *PSetSEMSpotSize)(unsigned __int32 CID, double SpotSize);
typedef __int32 (WINAPI *PSetSEMDetector)(unsigned __int32 CID, int Channel, char* DetectorName);
typedef __int32 (WINAPI *PGetSEMDetector)(unsigned __int32 CID, int Channel, char* DetectorName, __int32 BufSize);
typedef __int32 (WINAPI *PSetSEMStageData)(unsigned __int32 CID, double XPos, double YPos, double ZPos, double Tilt, double Rotation);
typedef __int32 (WINAPI *PGetSEMStageData)(unsigned __int32 CID, double& XPos, double& YPos, double& ZPos, double& Tilt, double& Rotation);
typedef __int32 (WINAPI *PGetSEMStageRange)(unsigned __int32 CID, double& Xmin, double& Xmax, double& Ymin, double& Ymax, double& Zmin, double& Zmax, double& Tmin, double& Tmax, double& Rmin, double& Rmax);
typedef __int32 (WINAPI *PGetSEMStageState)(unsigned __int32 CID, __int32& State);
typedef __int32 (WINAPI *PGetSEMCapabilities)(unsigned __int32 CID, char* Capabilities, __int32 BufSize);
typedef __int32 (WINAPI *PGetSEMInfo)(unsigned __int32 CID, char* Info, __int32 BufSize);
typedef __int32 (WINAPI *PSetSEMExternalOn)(unsigned __int32 CID);
typedef __int32 (WINAPI *PSetSEMExternalOff)(unsigned __int32 CID);
typedef __int32 (WINAPI *PResetSEMCommunication)(unsigned __int32 CID);
typedef __int32 (WINAPI *PSwitchSEMOff)(unsigned __int32 CID, bool HVOff, bool BeamCurrentOff, bool BeamBlank);
typedef __int32 (WINAPI *PEDSSetDetectorPosition)(unsigned __int32 CID, __int32 Detector, __int32 Position);
typedef __int32 (WINAPI *PEDSGetDetectorPosition)(unsigned __int32 CID, __int32 Detector, __int32& Position);
typedef __int32 (WINAPI *PHyMapStart)(unsigned __int32 CID, __int32 SPU, unsigned __int32 PixelTime, unsigned __int32 RealTime);
typedef __int32 (WINAPI *PHyMapStartEx)(unsigned __int32 CID, __int32 SPU, unsigned __int32 PixelTime, unsigned __int32 RealTime, const TFeatureData& Region);
typedef __int32 (WINAPI *PHyMapStartWithProfile)(unsigned __int32 CID, __int32 SPU, unsigned __int32 PixelTime, const TFeatureData& Region, char* Profile);
typedef __int32 (WINAPI *PHyMapCreateProfile)(const TRTHyMapProfileSettings& MapSettings, char* Profile, __int32& BufSize);
typedef __int32 (WINAPI *PSetDataAndProfileToUI)(unsigned __int32 CID, char* DataFileName, char* Profile);
typedef __int32 (WINAPI *PHyMapQuantifyMaxPixelSpectrum)(unsigned int CID, char* MethodName, char* Params, char* ResultBuf, int ResultBufSize);
typedef __int32 (WINAPI *PEBSDGetAcquisitionProfiles)(unsigned __int32 CID, char* Profiles, __int32 BufSize);
typedef __int32 (WINAPI *PEBSDSelectAcquisitionProfile)(unsigned __int32 CID, char* Profile);
typedef __int32 (WINAPI *PEBSDStartAcquisition)(unsigned __int32 CID);
typedef __int32 (WINAPI *PEBSDStartAcquisitionWithProfile)(unsigned __int32 CID, char* Profile);
typedef __int32 (WINAPI *PEBSDStopAcquisition)(unsigned __int32 CID);
typedef __int32 (WINAPI *PEBSDGetAcquisitionState)(unsigned __int32 CID, __int32& CurrentLine, __int32& PercentReady, __int32& IndexingPercentReady, bool& AcquisitionRunning, bool& IndexingRunning);
typedef __int32 (WINAPI *PEBSDSaveToFile)(unsigned __int32 CID, char* FileName, bool WithEdx, bool WithPatterns);
typedef __int32 (WINAPI *PEBSDExportData)(unsigned __int32 CID, char* BaseFileName, __int32 ExportOptions);
typedef __int32 (WINAPI *PEBSDExportDataBuffer)(unsigned __int32 CID, void* Buffer, int& BufferSize, int ExportOptions);
typedef __int32 (WINAPI *PEBSDExportResults)(unsigned __int32 CID, char* BaseFileName);
typedef __int32 (WINAPI *PEBSDGetDetectorPosition)(unsigned __int32 CID, double& Position);
typedef __int32 (WINAPI *PEBSDSetDetectorPosition)(unsigned __int32 CID, double Position, double Speed);
typedef __int32 (WINAPI *PEBSDImageAcquireEx)(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY);
typedef __int32 (WINAPI *PEBSDImageAcquireWithPC)(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY, int NFrameAvg, double& PCX, double& PCY, double& PCL);
typedef __int32 (WINAPI *PEBSDImageAcquireRawDataFromPosition)(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY, int& Width, int& Height, int& PixelBytes);
typedef __int32 (WINAPI *PEBSDImageAcquireRawDataFromPositionWithPC)(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY, int NFrameAvg, double& PCX, double& PCY, double& PCL, int& Width, int& Height, int& PixelBytes);
typedef __int32 (WINAPI *PEBSDPointListImageAcquireWithPC)(unsigned __int32 CID, void* Buffer, int& BufSize, unsigned __int32 PointCount, PMultiPointList Points, int NFrameAvg, double& PCX, double& PCY, double& PCL, int& Width, int& Height, int& PixelBytes);
typedef __int32 (WINAPI *PEBSDPointListImageAcquireRawDataWithPC)(unsigned __int32 CID, void* Buffer, int& BufSize, unsigned __int32 PointCount, PMultiPointList Points, int NFrameAvg, double& PCX, double& PCY, double& PCL, int& Width, int& Height, int& PixelBytes);
typedef __int32 (WINAPI *PEBSDStartCalibration)(unsigned __int32 CID, PRTEBSDCalibSettings Settings);
typedef __int32 (WINAPI *PEBSDStopCalibration)(unsigned __int32 CID);
typedef __int32 (WINAPI *PEBSDGetCalibrationState)(unsigned __int32 CID, __int32& CurrentLine, __int32& PercentReady, bool& Running);
typedef __int32 (WINAPI *PEBSDSaveEBSPImageFromPosition)(unsigned __int32 CID, char* aBaseFilename, __int32 X, __int32 Y);
typedef __int32 (WINAPI *PEBSDSetExposureTime)(unsigned __int32 CID, __int32 ExposureTime);
typedef __int32 (WINAPI *PEBSDGetExposureTime)(unsigned __int32 CID, __int32& ExposureTime);
typedef __int32 (WINAPI *PEBSDGetImageConfiguration)(unsigned __int32 CID, __int32& Width, __int32& Height);
typedef __int32 (WINAPI *PEBSDSetGain)(unsigned __int32 CID, __int32 Value);
typedef __int32 (WINAPI *PEBSDGetGain)(unsigned __int32 CID, __int32& Value);
typedef __int32 (WINAPI *PEBSDGetTilt)(unsigned __int32 CID, double& Value);
typedef __int32 (WINAPI *PEBSDGetAvailablePatternFormatCount)(unsigned __int32 CID, __int32& Count);
typedef __int32 (WINAPI *PEBSDGetAvailablePatternFormat)(unsigned __int32 CID, const __int32 FormatIndex, __int32& Width, __int32& Height);
typedef __int32 (WINAPI *PEBSDSetPatternFormat)(unsigned __int32 CID, const __int32 FormatIndex);
typedef __int32 (WINAPI *PEBSDSetPattern16bitMode)(unsigned __int32 CID, const bool Value);
typedef __int32 (WINAPI *PEBSDGetEstimatedMappingTime)(unsigned __int32 CID, __int32& Time);
typedef __int32 (WINAPI *PEBSDStartAcquisitionFromPointList)(unsigned __int32 CID, PPointArray PointList, __int32 pointcount);
typedef __int32 (WINAPI *PEBSDGetPointResults)(unsigned __int32 CID, PEBSDIndexingResultArray PointResults, __int32 & pointcount);

// DLL Handle
HMODULE hEspritDllBaseAddress;

// global callback function pointers
PImageGetConfiguration pImageGetConfiguration = NULL;
PImageSetConfiguration pImageSetConfiguration = NULL;
PImageSetExternalScan pImageSetExternalScan = NULL;
PImageAquireImage pImageAquireImage = NULL;
PImageAquireImageEx pImageAquireImageEx = NULL;
PImageGetFieldWidth pImageGetFieldWidth = NULL;
PImageSetExternalDriftCorrection pImageSetExternalDriftCorrection = NULL;
PImageGetDriftCorrectionActive pImageGetDriftCorrectionActive = NULL;
PImageGetLatestKnownScanPosition pImageGetLatestKnownScanPosition = NULL;
PImageGetScannedSegmentsCount pImageGetScannedSegmentsCount = NULL;
PImageSetPoint pImageSetPoint = NULL;
PStartPointListMeasurement pStartPointListMeasurement = NULL;
PGetPointListSpectrum pGetPointListSpectrum = NULL;
PQuantifyPointListSpectrum pQuantifyPointListSpectrum = NULL;
PSavePointListSpectrum pSavePointListSpectrum = NULL;
PStartFeatureListMeasurement pStartFeatureListMeasurement = NULL;
PGetFeatureListSpectrum pGetFeatureListSpectrum = NULL;
PQuantifyFeatureListSpectrum pQuantifyFeatureListSpectrum = NULL;
PSaveFeatureListSpectrum pSaveFeatureListSpectrum = NULL;
PSetSEMData pSetSEMData = NULL;
PGetSEMData pGetSEMData = NULL;
PSetSEMParameter pSetSEMParameter = NULL;
PGetSEMParameter pGetSEMParameter = NULL;
PGetSEMBCData pGetSEMBCData = NULL;
PSetSEMBCData pSetSEMBCData = NULL;
PGetSEMProbeCurrent pGetSEMProbeCurrent = NULL;
PSetSEMProbeCurrent pSetSEMProbeCurrent = NULL;
PGetSEMSpotSize pGetSEMSpotSize = NULL;
PSetSEMSpotSize pSetSEMSpotSize = NULL;
PSetSEMDetector pSetSEMDetector = NULL;
PGetSEMDetector pGetSEMDetector = NULL;
PSetSEMStageData pSetSEMStageData = NULL;
PGetSEMStageData pGetSEMStageData = NULL;
PGetSEMStageRange pGetSEMStageRange = NULL;
PGetSEMStageState pGetSEMStageState = NULL;
PGetSEMCapabilities pGetSEMCapabilities = NULL;
PGetSEMInfo pGetSEMInfo = NULL;
PSetSEMExternalOn pSetSEMExternalOn = NULL;
PSetSEMExternalOff pSetSEMExternalOff = NULL;
PResetSEMCommunication pResetSEMCommunication = NULL;
PSwitchSEMOff pSwitchSEMOff = NULL;
PEDSSetDetectorPosition pEDSSetDetectorPosition = NULL;
PEDSGetDetectorPosition pEDSGetDetectorPosition = NULL;
PHyMapStart pHyMapStart = NULL;
PHyMapStartEx pHyMapStartEx = NULL;
PHyMapStartWithProfile pHyMapStartWithProfile = NULL;
PHyMapCreateProfile pHyMapCreateProfile = NULL;
PSetDataAndProfileToUI pSetDataAndProfileToUI = NULL;
PHyMapQuantifyMaxPixelSpectrum pHyMapQuantifyMaxPixelSpectrum = NULL;
PEBSDGetAcquisitionProfiles pEBSDGetAcquisitionProfiles = NULL;
PEBSDSelectAcquisitionProfile pEBSDSelectAcquisitionProfile = NULL;
PEBSDStartAcquisition pEBSDStartAcquisition = NULL;
PEBSDStartAcquisitionWithProfile pEBSDStartAcquisitionWithProfile = NULL;
PEBSDStopAcquisition pEBSDStopAcquisition = NULL;
PEBSDGetAcquisitionState pEBSDGetAcquisitionState = NULL;
PEBSDSaveToFile pEBSDSaveToFile = NULL;
PEBSDExportData pEBSDExportData = NULL;
PEBSDExportDataBuffer pEBSDExportDataBuffer = NULL;
PEBSDExportResults pEBSDExportResults = NULL;
PEBSDGetDetectorPosition pEBSDGetDetectorPosition = NULL;
PEBSDSetDetectorPosition pEBSDSetDetectorPosition = NULL;
PEBSDImageAcquireEx pEBSDImageAcquireEx = NULL;
PEBSDImageAcquireWithPC pEBSDImageAcquireWithPC = NULL;
PEBSDImageAcquireRawDataFromPosition pEBSDImageAcquireRawDataFromPosition = NULL;
PEBSDImageAcquireRawDataFromPositionWithPC pEBSDImageAcquireRawDataFromPositionWithPC = NULL;
PEBSDPointListImageAcquireWithPC pEBSDPointListImageAcquireWithPC = NULL;
PEBSDPointListImageAcquireRawDataWithPC pEBSDPointListImageAcquireRawDataWithPC = NULL;
PEBSDStartCalibration pEBSDStartCalibration = NULL;
PEBSDStopCalibration pEBSDStopCalibration = NULL;
PEBSDGetCalibrationState pEBSDGetCalibrationState = NULL;
PEBSDSaveEBSPImageFromPosition pEBSDSaveEBSPImageFromPosition = NULL;
PEBSDSetExposureTime pEBSDSetExposureTime = NULL;
PEBSDGetExposureTime pEBSDGetExposureTime = NULL;
PEBSDGetImageConfiguration pEBSDGetImageConfiguration = NULL;
PEBSDSetGain pEBSDSetGain = NULL;
PEBSDGetGain pEBSDGetGain = NULL;
PEBSDGetTilt pEBSDGetTilt = NULL;
PEBSDGetAvailablePatternFormatCount pEBSDGetAvailablePatternFormatCount = NULL;
PEBSDGetAvailablePatternFormat pEBSDGetAvailablePatternFormat = NULL;
PEBSDSetPatternFormat pEBSDSetPatternFormat = NULL;
PEBSDSetPattern16bitMode pEBSDSetPattern16bitMode = NULL;
PEBSDGetEstimatedMappingTime pEBSDGetEstimatedMappingTime = NULL;
PEBSDStartAcquisitionFromPointList pEBSDStartAcquisitionFromPointList = NULL;
PEBSDGetPointResults pEBSDGetPointResults = NULL;

bool LoadEspritAPI()
{
#ifdef _WIN64
   const wchar_t* csAPILibFile = L"Bruker.API.Esprit64.DLL";
#else
   const wchar_t* csAPILibFile = L"Bruker.API.Esprit.DLL";
#endif

   LoadCommonFunctions(csAPILibFile);
	hEspritDllBaseAddress = LoadLibrary(csAPILibFile);
	if (!hEspritDllBaseAddress)
	{ 
		DWORD lastError = GetLastError();
		TCHAR buf[100];
		int j = _stprintf_s(buf, 100, _T("Esprit.cpp: Failed to load DLL %s \n"), csAPILibFile);
		j += _stprintf_s(buf + j, 100-j, _T("Esprit.cpp: ErrorCode: %d \n"), lastError);
		OutputDebugString(buf);
		return false;
	}

	pImageGetConfiguration = (PImageGetConfiguration)GetProcAddress(hEspritDllBaseAddress, "ImageGetConfiguration");
	if (!pImageGetConfiguration) OutputDebugString(_T("Failed to load DLL function ImageGetConfiguration\n"));

	pImageSetConfiguration = (PImageSetConfiguration)GetProcAddress(hEspritDllBaseAddress, "ImageSetConfiguration");
	if (!pImageSetConfiguration) OutputDebugString(_T("Failed to load DLL function ImageSetConfiguration\n"));

	pImageSetExternalScan = (PImageSetExternalScan)GetProcAddress(hEspritDllBaseAddress, "ImageSetExternalScan");
	if (!pImageSetExternalScan) OutputDebugString(_T("Failed to load DLL function ImageSetExternalScan\n"));

	pImageAquireImage = (PImageAquireImage)GetProcAddress(hEspritDllBaseAddress, "ImageAquireImage");
	if (!pImageAquireImage) OutputDebugString(_T("Failed to load DLL function ImageAquireImage\n"));

	pImageAquireImageEx = (PImageAquireImageEx)GetProcAddress(hEspritDllBaseAddress, "ImageAquireImageEx");
	if (!pImageAquireImageEx) OutputDebugString(_T("Failed to load DLL function ImageAquireImageEx\n"));

	pImageGetFieldWidth = (PImageGetFieldWidth)GetProcAddress(hEspritDllBaseAddress, "ImageGetFieldWidth");
	if (!pImageGetFieldWidth) OutputDebugString(_T("Failed to load DLL function ImageGetFieldWidth\n"));

	pImageSetExternalDriftCorrection = (PImageSetExternalDriftCorrection)GetProcAddress(hEspritDllBaseAddress, "ImageSetExternalDriftCorrection");
	if (!pImageSetExternalDriftCorrection) OutputDebugString(_T("Failed to load DLL function ImageSetExternalDriftCorrection\n"));

	pImageGetDriftCorrectionActive = (PImageGetDriftCorrectionActive)GetProcAddress(hEspritDllBaseAddress, "ImageGetDriftCorrectionActive");
	if (!pImageGetDriftCorrectionActive) OutputDebugString(_T("Failed to load DLL function ImageGetDriftCorrectionActive\n"));

	pImageGetLatestKnownScanPosition = (PImageGetLatestKnownScanPosition)GetProcAddress(hEspritDllBaseAddress, "ImageGetLatestKnownScanPosition");
	if (!pImageGetLatestKnownScanPosition) OutputDebugString(_T("Failed to load DLL function ImageGetLatestKnownScanPosition\n"));

	pImageGetScannedSegmentsCount = (PImageGetScannedSegmentsCount)GetProcAddress(hEspritDllBaseAddress, "ImageGetScannedSegmentsCount");
	if (!pImageGetScannedSegmentsCount) OutputDebugString(_T("Failed to load DLL function ImageGetScannedSegmentsCount\n"));

	pImageSetPoint = (PImageSetPoint)GetProcAddress(hEspritDllBaseAddress, "ImageSetPoint");
	if (!pImageSetPoint) OutputDebugString(_T("Failed to load DLL function ImageSetPoint\n"));

	pStartPointListMeasurement = (PStartPointListMeasurement)GetProcAddress(hEspritDllBaseAddress, "StartPointListMeasurement");
	if (!pStartPointListMeasurement) OutputDebugString(_T("Failed to load DLL function StartPointListMeasurement\n"));
	
	pGetPointListSpectrum = (PGetPointListSpectrum)GetProcAddress(hEspritDllBaseAddress, "GetPointListSpectrum");
	if (!pGetPointListSpectrum) OutputDebugString(_T("Failed to load DLL function GetPointListSpectrum\n"));

	pQuantifyPointListSpectrum = (PQuantifyPointListSpectrum)GetProcAddress(hEspritDllBaseAddress, "QuantifyPointListSpectrum");
	if (!pQuantifyPointListSpectrum) OutputDebugString(_T("Failed to load DLL function QuantifyPointListSpectrum\n"));

	pSavePointListSpectrum = (PSavePointListSpectrum)GetProcAddress(hEspritDllBaseAddress, "SavePointListSpectrum");
	if (!pSavePointListSpectrum) OutputDebugString(_T("Failed to load DLL function SavePointListSpectrum\n"));

	pStartFeatureListMeasurement = (PStartFeatureListMeasurement)GetProcAddress(hEspritDllBaseAddress, "StartFeatureListMeasurement");
	if (!pStartFeatureListMeasurement) OutputDebugString(_T("Failed to load DLL function StartFeatureListMeasurement\n"));

	pGetFeatureListSpectrum = (PGetFeatureListSpectrum)GetProcAddress(hEspritDllBaseAddress, "GetFeatureListSpectrum");
	if (!pGetFeatureListSpectrum) OutputDebugString(_T("Failed to load DLL function GetFeatureListSpectrum\n"));

	pQuantifyFeatureListSpectrum = (PQuantifyFeatureListSpectrum)GetProcAddress(hEspritDllBaseAddress, "QuantifyFeatureListSpectrum");
	if (!pQuantifyFeatureListSpectrum) OutputDebugString(_T("Failed to load DLL function QuantifyFeatureListSpectrum\n"));

	pSaveFeatureListSpectrum = (PSaveFeatureListSpectrum)GetProcAddress(hEspritDllBaseAddress, "SaveFeatureListSpectrum");
	if (!pSaveFeatureListSpectrum) OutputDebugString(_T("Failed to load DLL function SaveFeatureListSpectrum\n"));

	pSetSEMData = (PSetSEMData)GetProcAddress(hEspritDllBaseAddress, "SetSEMData");
	if (!pSetSEMData) OutputDebugString(_T("Failed to load DLL function SetSEMData\n"));

	pGetSEMData = (PGetSEMData)GetProcAddress(hEspritDllBaseAddress, "GetSEMData");
	if (!pGetSEMData) OutputDebugString(_T("Failed to load DLL function GetSEMData\n"));

	pSetSEMParameter = (PSetSEMParameter)GetProcAddress(hEspritDllBaseAddress, "SetSEMParameter");
	if (!pSetSEMParameter) OutputDebugString(_T("Failed to load DLL function SetSEMParameter\n"));

	pGetSEMParameter = (PGetSEMParameter)GetProcAddress(hEspritDllBaseAddress, "GetSEMParameter");
	if (!pGetSEMParameter) OutputDebugString(_T("Failed to load DLL function GetSEMParameter\n"));

	pGetSEMBCData = (PGetSEMBCData)GetProcAddress(hEspritDllBaseAddress, "GetSEMBCData");
	if (!pGetSEMBCData) OutputDebugString(_T("Failed to load DLL function GetSEMBCData\n"));

	pSetSEMBCData = (PSetSEMBCData)GetProcAddress(hEspritDllBaseAddress, "SetSEMBCData");
	if (!pSetSEMBCData) OutputDebugString(_T("Failed to load DLL function SetSEMBCData\n"));

	pGetSEMProbeCurrent = (PGetSEMProbeCurrent)GetProcAddress(hEspritDllBaseAddress, "GetSEMProbeCurrent");
	if (!pGetSEMProbeCurrent) OutputDebugString(_T("Failed to load DLL function GetSEMProbeCurrent\n"));

	pSetSEMProbeCurrent = (PSetSEMProbeCurrent)GetProcAddress(hEspritDllBaseAddress, "SetSEMProbeCurrent");
	if (!pSetSEMProbeCurrent) OutputDebugString(_T("Failed to load DLL function SetSEMProbeCurrent\n"));

	pGetSEMSpotSize = (PGetSEMSpotSize)GetProcAddress(hEspritDllBaseAddress, "GetSEMSpotSize");
	if (!pGetSEMSpotSize) OutputDebugString(_T("Failed to load DLL function GetSEMSpotSize\n"));

	pSetSEMSpotSize = (PSetSEMSpotSize)GetProcAddress(hEspritDllBaseAddress, "SetSEMSpotSize");
	if (!pSetSEMSpotSize) OutputDebugString(_T("Failed to load DLL function SetSEMSpotSize\n"));

	pSetSEMDetector = (PSetSEMDetector)GetProcAddress(hEspritDllBaseAddress, "SetSEMDetector");
	if (!pSetSEMDetector) OutputDebugString(_T("Failed to load DLL function SetSEMDetector\n"));

	pGetSEMDetector = (PGetSEMDetector)GetProcAddress(hEspritDllBaseAddress, "GetSEMDetector");
	if (!pGetSEMDetector) OutputDebugString(_T("Failed to load DLL function GetSEMDetector\n"));

	pSetSEMStageData = (PSetSEMStageData)GetProcAddress(hEspritDllBaseAddress, "SetSEMStageData");
	if (!pSetSEMStageData) OutputDebugString(_T("Failed to load DLL function SetSEMStageData\n"));

	pGetSEMStageData = (PGetSEMStageData)GetProcAddress(hEspritDllBaseAddress, "GetSEMStageData");
	if (!pGetSEMStageData) OutputDebugString(_T("Failed to load DLL function GetSEMStageData\n"));

	pGetSEMStageRange = (PGetSEMStageRange)GetProcAddress(hEspritDllBaseAddress, "GetSEMStageRange");
	if (!pGetSEMStageRange) OutputDebugString(_T("Failed to load DLL function GetSEMStageRange\n"));

	pGetSEMStageState = (PGetSEMStageState)GetProcAddress(hEspritDllBaseAddress, "GetSEMStageState");
	if (!pGetSEMStageState) OutputDebugString(_T("Failed to load DLL function GetSEMStageState\n"));

	pGetSEMCapabilities = (PGetSEMCapabilities)GetProcAddress(hEspritDllBaseAddress, "GetSEMCapabilities");
	if (!pGetSEMCapabilities) OutputDebugString(_T("Failed to load DLL function GetSEMCapabilities\n"));

	pGetSEMInfo = (PGetSEMInfo)GetProcAddress(hEspritDllBaseAddress, "GetSEMInfo");
	if (!pGetSEMInfo) OutputDebugString(_T("Failed to load DLL function GetSEMInfo\n"));

	pSetSEMExternalOn = (PSetSEMExternalOn)GetProcAddress(hEspritDllBaseAddress, "SetSEMExternalOn");
	if (!pSetSEMExternalOn) OutputDebugString(_T("Failed to load DLL function SetSEMExternalOn\n"));

	pSetSEMExternalOff = (PSetSEMExternalOff)GetProcAddress(hEspritDllBaseAddress, "SetSEMExternalOff");
	if (!pSetSEMExternalOff) OutputDebugString(_T("Failed to load DLL function SetSEMExternalOff\n"));

	pResetSEMCommunication = (PResetSEMCommunication)GetProcAddress(hEspritDllBaseAddress, "ResetSEMCommunication");
	if (!pResetSEMCommunication) OutputDebugString(_T("Failed to load DLL function ResetSEMCommunication\n"));

	pSwitchSEMOff = (PSwitchSEMOff)GetProcAddress(hEspritDllBaseAddress, "SwitchSEMOff");
	if (!pSwitchSEMOff) OutputDebugString(_T("Failed to load DLL function SwitchSEMOff\n"));

	pEDSSetDetectorPosition = (PEDSSetDetectorPosition)GetProcAddress(hEspritDllBaseAddress, "EDSSetDetectorPosition");
	if (!pEDSSetDetectorPosition) OutputDebugString(_T("Failed to load DLL function EDSSetDetectorPosition\n"));

	pEDSGetDetectorPosition = (PEDSGetDetectorPosition)GetProcAddress(hEspritDllBaseAddress, "EDSGetDetectorPosition");
	if (!pEDSGetDetectorPosition) OutputDebugString(_T("Failed to load DLL function EDSGetDetectorPosition\n"));

	pHyMapStart = (PHyMapStart)GetProcAddress(hEspritDllBaseAddress, "HyMapStart");
	if (!pHyMapStart) OutputDebugString(_T("Failed to load DLL function HyMapStart\n"));

	pHyMapStartEx = (PHyMapStartEx)GetProcAddress(hEspritDllBaseAddress, "HyMapStartEx");
	if (!pHyMapStartEx) OutputDebugString(_T ("Failed to load DLL function HyMapStartEx\n"));

	pHyMapStartWithProfile = (PHyMapStartWithProfile)GetProcAddress(hEspritDllBaseAddress, "HyMapStartWithProfile");
	if (!pHyMapStartWithProfile) OutputDebugString(_T("Failed to load DLL function HyMapStartWithProfile\n"));

	pHyMapCreateProfile = (PHyMapCreateProfile)GetProcAddress(hEspritDllBaseAddress, "HyMapCreateProfile");
	if (!pHyMapCreateProfile) OutputDebugString(_T("Failed to load DLL function HyMapCreateProfile\n"));

	pSetDataAndProfileToUI = (PSetDataAndProfileToUI)GetProcAddress(hEspritDllBaseAddress, "SetDataAndProfileToUI");
	if (!pSetDataAndProfileToUI) OutputDebugString(_T("Failed to load DLL function SetDataAndProfileToUI\n"));

	pHyMapQuantifyMaxPixelSpectrum = (PHyMapQuantifyMaxPixelSpectrum)GetProcAddress(hEspritDllBaseAddress, "HyMapQuantifyMaxPixelSpectrum");
	if (!pHyMapQuantifyMaxPixelSpectrum) OutputDebugString(_T("Failed to load DLL function HyMapQuantifyMaxPixelSpectrum\n"));

	pEBSDGetAcquisitionProfiles = (PEBSDGetAcquisitionProfiles)GetProcAddress(hEspritDllBaseAddress, "EBSDGetAcquisitionProfiles");
	if (!pEBSDGetAcquisitionProfiles) OutputDebugString(_T("Failed to load DLL function EBSDGetAcquisitionProfiles\n"));

	pEBSDSelectAcquisitionProfile = (PEBSDSelectAcquisitionProfile)GetProcAddress(hEspritDllBaseAddress, "EBSDSelectAcquisitionProfile");
	if (!pEBSDSelectAcquisitionProfile) OutputDebugString(_T("Failed to load DLL function EBSDSelectAcquisitionProfile\n"));

	pEBSDStartAcquisition = (PEBSDStartAcquisition)GetProcAddress(hEspritDllBaseAddress, "EBSDStartAcquisition");
	if (!pEBSDStartAcquisition) OutputDebugString(_T("Failed to load DLL function EBSDStartAcquisition\n"));
	
	pEBSDStartAcquisitionWithProfile = (PEBSDStartAcquisitionWithProfile)GetProcAddress(hEspritDllBaseAddress, "EBSDStartAcquisitionWithProfile");
	if (!pEBSDStartAcquisitionWithProfile) OutputDebugString(_T("Failed to load DLL function EBSDStartAcquisitionWithProfile\n"));

	pEBSDStopAcquisition = (PEBSDStopAcquisition)GetProcAddress(hEspritDllBaseAddress, "EBSDStopAcquisition");
	if (!pEBSDStopAcquisition) OutputDebugString(_T("Failed to load DLL function EBSDStopAcquisition\n"));

	pEBSDGetAcquisitionState = (PEBSDGetAcquisitionState)GetProcAddress(hEspritDllBaseAddress, "EBSDGetAcquisitionState");
	if (!pEBSDGetAcquisitionState) OutputDebugString(_T("Failed to load DLL function EBSDGetAcquisitionState\n"));

	pEBSDSaveToFile = (PEBSDSaveToFile)GetProcAddress(hEspritDllBaseAddress, "EBSDSaveToFile");
	if (!pEBSDSaveToFile) OutputDebugString(_T("Failed to load DLL function EBSDSaveToFile\n"));

	pEBSDExportData = (PEBSDExportData)GetProcAddress(hEspritDllBaseAddress, "EBSDExportData");
	if (!pEBSDExportData) OutputDebugString(_T("Failed to load DLL function EBSDExportData\n"));

	pEBSDExportDataBuffer = (PEBSDExportDataBuffer)GetProcAddress(hEspritDllBaseAddress, "EBSDExportDataBuffer");
	if (!pEBSDExportDataBuffer) OutputDebugString(_T("Failed to load DLL function EBSDExportDataBuffer\n"));

	pEBSDExportResults = (PEBSDExportResults)GetProcAddress(hEspritDllBaseAddress, "EBSDExportResults");
	if (!pEBSDExportResults) OutputDebugString(_T("Failed to load DLL function EBSDExportResults\n"));

	pEBSDGetDetectorPosition = (PEBSDGetDetectorPosition)GetProcAddress(hEspritDllBaseAddress, "EBSDGetDetectorPosition");
	if (!pEBSDGetDetectorPosition) OutputDebugString(_T("Failed to load DLL function EBSDGetDetectorPosition\n"));

	pEBSDSetDetectorPosition = (PEBSDSetDetectorPosition)GetProcAddress(hEspritDllBaseAddress, "EBSDSetDetectorPosition");
	if (!pEBSDSetDetectorPosition) OutputDebugString(_T("Failed to load DLL function EBSDSetDetectorPosition\n"));

	pEBSDImageAcquireEx = (PEBSDImageAcquireEx)GetProcAddress(hEspritDllBaseAddress, "EBSDImageAcquireEx");
	if (!pEBSDImageAcquireEx) OutputDebugString(_T("Failed to load DLL function EBSDImageAcquireEx\n"));

	pEBSDImageAcquireWithPC = (PEBSDImageAcquireWithPC)GetProcAddress(hEspritDllBaseAddress, "EBSDImageAcquireWithPC");
	if (!pEBSDImageAcquireWithPC) OutputDebugString(_T("Failed to load DLL function EBSDImageAcquireWithPC\n"));

	pEBSDImageAcquireRawDataFromPosition = (PEBSDImageAcquireRawDataFromPosition)GetProcAddress(hEspritDllBaseAddress, "EBSDImageAcquireRawDataFromPosition");
	if (!pEBSDImageAcquireRawDataFromPosition) OutputDebugString(_T("Failed to load DLL function EBSDImageAcquireRawDataFromPosition\n"));

	pEBSDImageAcquireRawDataFromPositionWithPC = (PEBSDImageAcquireRawDataFromPositionWithPC)GetProcAddress(hEspritDllBaseAddress, "EBSDImageAcquireRawDataFromPositionWithPC");
	if (!pEBSDImageAcquireRawDataFromPositionWithPC) OutputDebugString(_T("Failed to load DLL function EBSDImageAcquireRawDataFromPositionWithPC\n"));

	pEBSDPointListImageAcquireWithPC = (PEBSDPointListImageAcquireWithPC)GetProcAddress(hEspritDllBaseAddress, "EBSDPointListImageAcquireWithPC");
	if (!pEBSDPointListImageAcquireWithPC) OutputDebugString(_T("Failed to load DLL function EBSDPointListImageAcquireWithPC\n"));

	pEBSDPointListImageAcquireRawDataWithPC = (PEBSDPointListImageAcquireRawDataWithPC)GetProcAddress(hEspritDllBaseAddress, "EBSDPointListImageAcquireRawDataWithPC");
	if (!pEBSDPointListImageAcquireRawDataWithPC) OutputDebugString(_T("Failed to load DLL function EBSDPointListImageAcquireRawDataWithPC\n"));

	pEBSDStartCalibration = (PEBSDStartCalibration)GetProcAddress(hEspritDllBaseAddress, "EBSDStartCalibration");
	if (!pEBSDStartCalibration) OutputDebugString(_T("Failed to load DLL function EBSDStartCalibration\n"));

	pEBSDStopCalibration = (PEBSDStopCalibration)GetProcAddress(hEspritDllBaseAddress, "EBSDStopCalibration");
	if (!pEBSDStopCalibration) OutputDebugString(_T("Failed to load DLL function EBSDStopCalibration\n"));

	pEBSDGetCalibrationState = (PEBSDGetCalibrationState)GetProcAddress(hEspritDllBaseAddress, "EBSDGetCalibrationState");
	if (!pEBSDGetCalibrationState) OutputDebugString(_T("Failed to load DLL function EBSDGetCalibrationState\n"));

	pEBSDSaveEBSPImageFromPosition = (PEBSDSaveEBSPImageFromPosition)GetProcAddress(hEspritDllBaseAddress, "EBSDSaveEBSPImageFromPosition");
	if (!pEBSDSaveEBSPImageFromPosition) OutputDebugString(_T("Failed to load DLL function EBSDSaveEBSPImageFromPosition\n"));

	pEBSDSetExposureTime = (PEBSDSetExposureTime)GetProcAddress(hEspritDllBaseAddress, "EBSDSetExposureTime");
	if (!pEBSDSetExposureTime) OutputDebugString(_T("Failed to load DLL function EBSDSetExposureTime\n"));

	pEBSDGetExposureTime = (PEBSDGetExposureTime)GetProcAddress(hEspritDllBaseAddress, "EBSDGetExposureTime");
	if (!pEBSDGetExposureTime) OutputDebugString(_T("Failed to load DLL function EBSDGetExposureTime\n"));

	pEBSDGetImageConfiguration = (PEBSDGetImageConfiguration)GetProcAddress(hEspritDllBaseAddress, "EBSDGetImageConfiguration");
	if (!pEBSDGetImageConfiguration) OutputDebugString(_T("Failed to load DLL function EBSDGetImageConfiguration\n"));

	pEBSDSetGain = (PEBSDSetGain)GetProcAddress(hEspritDllBaseAddress, "EBSDSetGain");
	if (!pEBSDSetGain) OutputDebugString(_T("Failed to load DLL function EBSDSetGain\n"));

	pEBSDGetGain = (PEBSDGetGain)GetProcAddress(hEspritDllBaseAddress, "EBSDGetGain");
	if (!pEBSDGetGain) OutputDebugString(_T("Failed to load DLL function EBSDGetGain\n"));

	pEBSDGetTilt = (PEBSDGetTilt)GetProcAddress(hEspritDllBaseAddress, "EBSDGetTilt");
	if (!pEBSDGetTilt) OutputDebugString(_T("Failed to load DLL function EBSDGetTilt\n"));

	pEBSDGetAvailablePatternFormatCount = (PEBSDGetAvailablePatternFormatCount)GetProcAddress(hEspritDllBaseAddress, "EBSDGetAvailablePatternFormatCount");
	if (!pEBSDGetAvailablePatternFormatCount) OutputDebugString(_T("Failed to load DLL function EBSDGetAvailablePatternFormatCount\n"));

	pEBSDGetAvailablePatternFormat = (PEBSDGetAvailablePatternFormat)GetProcAddress(hEspritDllBaseAddress, "EBSDGetAvailablePatternFormat");
	if (!pEBSDGetAvailablePatternFormat) OutputDebugString(_T("Failed to load DLL function EBSDGetAvailablePatternFormat\n"));

	pEBSDSetPatternFormat = (PEBSDSetPatternFormat)GetProcAddress(hEspritDllBaseAddress, "EBSDSetPatternFormat");
	if (!pEBSDSetPatternFormat) OutputDebugString(_T("Failed to load DLL function EBSDSetPatternFormat\n"));
	
	pEBSDSetPattern16bitMode = (PEBSDSetPattern16bitMode)GetProcAddress(hEspritDllBaseAddress, "EBSDSetPattern16bitMode");
	if (!pEBSDSetPattern16bitMode) OutputDebugString(_T("Failed to load DLL function EBSDSetPattern16bitMode\n"));

	pEBSDGetEstimatedMappingTime = (PEBSDGetEstimatedMappingTime)GetProcAddress(hEspritDllBaseAddress, "EBSDGetEstimatedMappingTime");
	if (!pEBSDGetEstimatedMappingTime) OutputDebugString(_T("Failed to load DLL function EBSDGetEstimatedMappingTime\n"));

	pEBSDStartAcquisitionFromPointList = (PEBSDStartAcquisitionFromPointList)GetProcAddress(hEspritDllBaseAddress, "EBSDStartAcquisitionFromPointList");
	if (!pEBSDStartAcquisitionFromPointList) OutputDebugString(_T("Failed to load DLL function EBSDStartAcquisitionFromPointList\n"));

	pEBSDGetPointResults = (PEBSDGetPointResults)GetProcAddress(hEspritDllBaseAddress, "EBSDGetPointResults");
	if (!pEBSDGetPointResults) OutputDebugString(_T("Failed to load DLL function EBSDGetPointResults\n"));

	return true;
}


// Read current image device configuration
__int32 ImageGetConfiguration(unsigned __int32 CID, unsigned __int32& Width, unsigned __int32& Height, unsigned __int32& Average, bool& Ch1, bool& Ch2)
{
	if (pImageGetConfiguration)
		return pImageGetConfiguration(CID, Width, Height, Average, Ch1, Ch2);
	else return -1;
}

// Write current image device configuration
__int32 ImageSetConfiguration(unsigned __int32 CID, unsigned __int32 Width, unsigned __int32 Height, unsigned __int32 Average, bool Ch1, bool Ch2)
{
	if (pImageSetConfiguration)
		return pImageSetConfiguration(CID, Width, Height, Average, Ch1, Ch2);
	else return -1;
}

// Use external scan engine which triggers our scan generator trough an external signal
__int32 ImageSetExternalScan(unsigned __int32 CID, bool UseExternalScan)
{
	if (pImageSetExternalScan)
		return pImageSetExternalScan(CID, UseExternalScan);
	else return -1;
}

// Aquire new image and read image data
__int32 ImageAquireImage(unsigned __int32 CID, __int32 Ch, bool ShowProgress, void* Buffer, __int32& BufSize, PRTImageInfoEx ImgInfo)
{
	if (pImageAquireImage)
		return pImageAquireImage(CID, Ch, ShowProgress, Buffer, BufSize, ImgInfo);
	else return -1;
}

// Aquire new image and read image data
// Options		: Bit combination of the following values
//                cImgAcq_ShowProgress    = 1;
//                cImgAcq_UpdateSEMData   = 2;
__int32 ImageAquireImageEx(unsigned __int32 CID, __int32 Ch, void* Buffer, unsigned __int32 Options, __int32& BufSize, PRTImageInfoEx ImgInfo)
{
	if (pImageAquireImageEx)
		return pImageAquireImageEx(CID, Ch, Buffer, Options, BufSize, ImgInfo);
	else return -1;
}


// Read the image field width from scan settings and SEM magnification, microns unit
__int32 ImageGetFieldWidth(unsigned __int32 CID, double& FieldWidth)
{
	if (pImageGetFieldWidth)
		return pImageGetFieldWidth(CID, FieldWidth);
	else return -1;
}

// Set drift correction vector
__int32 ImageSetExternalDriftCorrection(unsigned __int32 CID, double ShiftX, double ShiftY)
{
	if (pImageSetExternalDriftCorrection)
		return pImageSetExternalDriftCorrection(CID, ShiftX, ShiftY);
	else return -1;
}

__int32 ImageGetDriftCorrectionActive(unsigned __int32 CID, bool& Active)
{
	if (pImageGetDriftCorrectionActive)
		return pImageGetDriftCorrectionActive(CID, Active);
	else return -1;
}

__int32 ImageGetLatestKnownScanPosition(unsigned __int32 CID, int& X, int& Y)
{
	if (pImageGetLatestKnownScanPosition)
		return pImageGetLatestKnownScanPosition(CID, X, Y);
	else return -1;
}

__int32 ImageGetScannedSegmentsCount(unsigned __int32 CID, __int64& aCount)
{
	if (pImageGetScannedSegmentsCount)
		return pImageGetScannedSegmentsCount(CID, aCount);
	else return -1;
}

// Set electron beam position in image
__int32 ImageSetPoint(unsigned __int32 CID, unsigned __int32 X, unsigned __int32 Y)
{
	if (pImageSetPoint)
		return pImageSetPoint(CID, X, Y);
	else return -1;
}

// functions to deal with point lists
// CID			: connection identifier
// SPU			: spectrometer index (1..n)
// SegmentCount,
// LineSegments	: description of points to measure
// RealTime		: acquisition time in ms
__int32 StartPointListMeasurement(unsigned __int32 CID, __int32 SPU, unsigned __int32 SegmentCount, PSegmentList LineSegments, unsigned __int32 RealTime)
{
	if (pStartPointListMeasurement)
		return pStartPointListMeasurement(CID, SPU, SegmentCount, LineSegments, RealTime);
	else return -1;
}


// CID			: connection identifier
// Index		: spectrum index (1..n)
// SpectrumBuf	: buffer to hold complete spectrum with header (around 20kB), must be allocated by caller
// BufSize		: size of spectrum buffer
__int32 GetPointListSpectrum(unsigned __int32 CID, __int32 Index, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize)
{
	if (pGetPointListSpectrum)
		return pGetPointListSpectrum(CID, Index, SpectrumBuf, BufSize);
	else return -1;
}

__int32 QuantifyPointListSpectrum(unsigned __int32 CID, __int32 Index, char* MethodName, char* Params, char* ResultBuf, __int32 ResultBufSize, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize)
{
	if (pQuantifyPointListSpectrum)
		return pQuantifyPointListSpectrum(CID, Index, MethodName, Params, ResultBuf, ResultBufSize, SpectrumBuf, BufSize);
	else return -1;
}

// CID			: connection identifier
// Index		: spectrum index (1..n)
// FileName		: filename to save to
__int32 SavePointListSpectrum(unsigned __int32 CID, __int32 Buffer, char* FileName)
{
	if (pSavePointListSpectrum)
		return pSavePointListSpectrum(CID, Buffer, FileName);
	else return -1;
}

///////////////////////////////////////////////////////////
// functions to deal with object lists                  ///
///////////////////////////////////////////////////////////
__int32 StartFeatureListMeasurement(unsigned __int32 CID, __int32 SPU, unsigned __int32 FeatureCount, PFeatureDataList Features, __int16** PixelTimes)
{
	if (pStartFeatureListMeasurement)
		return pStartFeatureListMeasurement(CID, SPU, FeatureCount, Features, PixelTimes);
	else return -1;
}

__int32 GetFeatureListSpectrum(unsigned __int32 CID, __int32 Index, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize)
{
	if (pGetFeatureListSpectrum)
		return pGetFeatureListSpectrum(CID, Index, SpectrumBuf, BufSize);
	else return -1;
}

__int32 QuantifyFeatureListSpectrum(unsigned __int32 CID, __int32 Index, char* MethodName, char* Params, char* ResultBuf, __int32 ResultBufSize, PRTSpectrumHeaderRec SpectrumBuf, __int32 BufSize)
{
	if (pQuantifyFeatureListSpectrum)
		return pQuantifyFeatureListSpectrum(CID, Index, MethodName, Params, ResultBuf, ResultBufSize, SpectrumBuf, BufSize);
	else return -1;
}

__int32 SaveFeatureListSpectrum(unsigned __int32 CID, __int32 Buffer, char* FileName)
{
	if (pSaveFeatureListSpectrum)
		return pSaveFeatureListSpectrum(CID, Buffer, FileName);
	else return -1;
}

///////////////////////////////////////////////////////////
/// functions to communicate with SEM                   ///
///////////////////////////////////////////////////////////

__int32 SetSEMData(unsigned __int32 CID, double Magnification, double HighVoltage, double WorkingDistance)
{
	if (pSetSEMData)
		return pSetSEMData(CID, Magnification, HighVoltage, WorkingDistance);
	else return -1;
}

__int32 GetSEMData(unsigned __int32 CID, double& Magnification, double& HighVoltage, double& WorkingDistance)
{
	if (pGetSEMData)
		return pGetSEMData(CID, Magnification, HighVoltage, WorkingDistance);
	else return -1;
}

__int32 SetSEMParameter(unsigned __int32 CID, char* Params, char* ValueIDs, double* Values)
{
	if (pSetSEMParameter)
		return pSetSEMParameter(CID, Params, ValueIDs, Values);
	else return -1;
}

__int32 GetSEMParameter(unsigned __int32 CID, char* Params, char* ValueIDs, double* Values)
{
	if (pGetSEMParameter)
		return pGetSEMParameter(CID, Params, ValueIDs, Values);
	else return -1;
}

__int32 GetSEMBCData(unsigned __int32 CID, double& Brightness, double& Contrast)
{
	if (pGetSEMBCData)
		return pGetSEMBCData(CID, Brightness, Contrast);
	else return -1;
}

__int32 SetSEMBCData(unsigned __int32 CID, double Brightness, double Contrast)
{
	if (pSetSEMBCData)
		return pSetSEMBCData(CID, Brightness, Contrast);
	else return -1;
}

__int32 GetSEMProbeCurrent(unsigned __int32 CID, double& ProbeCurrent)
{
	if (pGetSEMProbeCurrent)
		return pGetSEMProbeCurrent(CID, ProbeCurrent);
	else return -1;
}

__int32 SetSEMProbeCurrent(unsigned __int32 CID, double ProbeCurrent)
{
	if (pSetSEMProbeCurrent)
		return pSetSEMProbeCurrent(CID, ProbeCurrent);
	else return -1;
}

__int32 GetSEMSpotSize(unsigned __int32 CID, double& SpotSize)
{
	if (pGetSEMSpotSize)
		return pGetSEMSpotSize(CID, SpotSize);
	else return -1;
}

__int32 SetSEMSpotSize(unsigned __int32 CID, double SpotSize)
{
	if (pSetSEMSpotSize)
		return pSetSEMSpotSize(CID, SpotSize);
	else return -1;
}

__int32 SetSEMDetector(unsigned __int32 CID, int Channel, char* DetectorName)
{
	if (pSetSEMDetector)
		return pSetSEMDetector(CID, Channel, DetectorName);
	else return -1;
}

__int32 GetSEMDetector(unsigned __int32 CID, int Channel, char* DetectorName, __int32 BufSize)
{
	if (pGetSEMDetector)
		return pGetSEMDetector(CID, Channel, DetectorName, BufSize);
	else return -1;
}


__int32 SetSEMStageData(unsigned __int32 CID, double XPos, double YPos, double ZPos, double Tilt, double Rotation)
{
	if (pSetSEMStageData)
		return pSetSEMStageData(CID, XPos, YPos, ZPos, Tilt, Rotation);
	else return -1;
}

__int32 GetSEMStageData(unsigned __int32 CID, double& XPos, double& YPos, double& ZPos, double& Tilt, double& Rotation)
{
	if (pGetSEMStageData)
		return pGetSEMStageData(CID, XPos, YPos, ZPos, Tilt, Rotation);
	else return -1;
}

__int32 GetSEMStageRange(unsigned __int32 CID, double& Xmin, double& Xmax, double& Ymin, double& Ymax, double& Zmin, double& Zmax, double& Tmin, double& Tmax, double& Rmin, double& Rmax)
{
	if (pGetSEMStageRange)
		return pGetSEMStageRange(CID, Xmin, Xmax, Ymin, Ymax, Zmin, Zmax, Tmin, Tmax, Rmin, Rmax);
	else return -1;
}

__int32 GetSEMStageState(unsigned __int32 CID, __int32& State)
{
	if (pGetSEMStageState)
		return pGetSEMStageState(CID, State);
	else return -1;
}

__int32 GetSEMCapabilities(unsigned __int32 CID, char* Capabilities, __int32 BufSize)
{
	if (pGetSEMCapabilities)
		return pGetSEMCapabilities(CID, Capabilities, BufSize);
	else return -1;
}

__int32 GetSEMInfo(unsigned __int32 CID, char* Info, __int32 BufSize)
{
	if (pGetSEMInfo)
		return pGetSEMInfo(CID, Info, BufSize);
	else return -1;
}

__int32 SetSEMExternalOn(unsigned __int32 CID)
{
	if (pSetSEMExternalOn)
		return pSetSEMExternalOn(CID);
	else return -1;
}

__int32 SetSEMExternalOff(unsigned __int32 CID)
{
	if (pSetSEMExternalOff)
		return pSetSEMExternalOff(CID);
	else return -1;
}

__int32 ResetSEMCommunication(unsigned __int32 CID)
{
	if (pResetSEMCommunication)
		return pResetSEMCommunication(CID);
	else return -1;
}

__int32 SwitchSEMOff(unsigned __int32 CID, bool HVOff, bool BeamCurrentOff, bool BeamBlank)
{
	if (pSwitchSEMOff)
		return pSwitchSEMOff(CID, HVOff, BeamCurrentOff, BeamBlank);
	else return -1;
}

///////////////////////////////////////////////////////////
/// Move EDS detector                                   ///
///////////////////////////////////////////////////////////

// Detector		: Detector to be moved ( 1 in most cases )
// Position		: Position to move to ( 1 = Park position, 2 = Acquisition position )
__int32 EDSSetDetectorPosition(unsigned __int32 CID, __int32 Detector, __int32 Position)
{
	if (pEDSSetDetectorPosition)
		return pEDSSetDetectorPosition(CID, Detector, Position);
	else return -1;
}

// Detector		: Detector to ask for position ( 1 in most cases )
// Position		: Current position ( 1 = Park position, 2 = Acquisition position )
__int32 EDSGetDetectorPosition(unsigned __int32 CID, __int32 Detector, __int32& Position)
{
	if (pEDSGetDetectorPosition)
		return pEDSGetDetectorPosition(CID, Detector, Position);
	else return -1;
}


///////////////////////////////////////////////////////////
/// Mapping functions                                   ///
///////////////////////////////////////////////////////////

// PixelTime	: Dwell time per Pixel in microseconds
// RealTime		: Acquisition time in s, RealTime=0 does exactly 1 scan
__int32 HyMapStart(unsigned __int32 CID, __int32 SPU, unsigned __int32 PixelTime, unsigned __int32 RealTime)
{
	if (pHyMapStart)
		return pHyMapStart(CID, SPU, PixelTime, RealTime);
	else return -1;
}

// PixelTime	: Dwell time per Pixel in microseconds
// RealTime		: Acquisition time in s, RealTime=0 does exactly 1 scan
// Region		: Image region to be mapped
__int32 HyMapStartEx(unsigned __int32 CID, __int32 SPU, unsigned __int32 PixelTime, unsigned __int32 RealTime, const TFeatureData& Region)
{
	if (pHyMapStartEx)
		return pHyMapStartEx(CID, SPU, PixelTime, RealTime, Region);
	else return -1;
}

// PixelTime   : Dwell time per Pixel in microseconds
// RealTime    : Acquisition time in s, RealTime=0 does exactly 1 scan
// Region      : Image region to be mapped
// Profile     : XML serialized profile
__int32 HyMapStartWithProfile(unsigned __int32 CID, __int32 SPU, unsigned __int32 PixelTime, const TFeatureData& Region, char* Profile)
{
	if (pHyMapStartWithProfile)
		return pHyMapStartWithProfile(CID, SPU, PixelTime, Region, Profile);
	else return -1;
}

// MapSettings : Map settings
// Profile     : XML serialized profile
// BufSize     : Size of buffer
__int32 HyMapCreateProfile(const TRTHyMapProfileSettings& MapSettings, char* Profile, __int32& BufSize)
{
	if (pHyMapCreateProfile)
		return pHyMapCreateProfile(MapSettings, Profile, BufSize);
	else return -1;
}

// DataFileName: complete name of existing mapping data file
// Profile     : XML serialized EDS map profile
__int32 SetDataAndProfileToUI(unsigned __int32 CID, char* DataFileName, char* Profile)
{
	if (pSetDataAndProfileToUI)
		return pSetDataAndProfileToUI(CID, DataFileName, Profile);
	else return -1;
}


__int32 HyMapQuantifyMaxPixelSpectrum(unsigned int CID, char* MethodName, char* Params, char* ResultBuf, int ResultBufSize)
{
	if (pHyMapQuantifyMaxPixelSpectrum)
		return pHyMapQuantifyMaxPixelSpectrum(CID, MethodName, Params, ResultBuf, ResultBufSize);
	else return -1;
}


///////////////////////////////////////////////////////////
/// EBSD functions                                      ///
///////////////////////////////////////////////////////////

// Retrieve the list of predefined  acquisition setups
// Profiles    : buffer to store the list information
// BufSize    : Size of buffer
__int32 EBSDGetAcquisitionProfiles(unsigned __int32 CID, char* Profiles, __int32 BufSize)
{
	if (pEBSDGetAcquisitionProfiles)
		return pEBSDGetAcquisitionProfiles(CID, Profiles, BufSize);
	else return -1;
}

// Load a predefined  acquisition setup
// Profile    : buffer with profile name to select
__int32 EBSDSelectAcquisitionProfile(unsigned __int32 CID, char* Profile)
{
	if (pEBSDSelectAcquisitionProfile)
		return pEBSDSelectAcquisitionProfile(CID, Profile);
	else return -1;
}

// Start EBSD acquisition with selected setup
__int32 EBSDStartAcquisition(unsigned __int32 CID)
{
	if (pEBSDStartAcquisition)
		return pEBSDStartAcquisition(CID);
	else return -1;
}

// Start EBSD acquisition with defined profile data
__int32 EBSDStartAcquisitionWithProfile(unsigned __int32 CID, char* Profile)
{
	if (pEBSDStartAcquisitionWithProfile)
		return pEBSDStartAcquisitionWithProfile(CID, Profile);
	else return -1;
}

// Stop EBSD acquisition
__int32 EBSDStopAcquisition(unsigned __int32 CID)
{
	if (pEBSDStopAcquisition)
		return pEBSDStopAcquisition(CID);
	else return -1;
}

// Retrieve EBSD acquisition state
// CurrentLine			: current acquisition Y -position
// PercentReady			: Current state of Acquisition in %
// IndexingPercentReady : Current State of Indexing in %
// AcquisitionRunning	: Is just giving the running state of the Acquisition
// IndexingRunning		: Is just giving the running state of the Indexing
__int32 EBSDGetAcquisitionState(unsigned __int32 CID, __int32& CurrentLine, __int32& PercentReady, __int32& IndexingPercentReady, bool& AcquisitionRunning, bool& IndexingRunning)
{
	if (pEBSDGetAcquisitionState)
		return pEBSDGetAcquisitionState(CID, CurrentLine, PercentReady, IndexingPercentReady, AcquisitionRunning, IndexingRunning);
	else return -1;
}

// Save EBSD acquisition data to file in Bruker format
// FileName		: File name for the file to store information (*.bcf)
// SaveOptions	: Bit flags to specify which information has to be stored (frames, detected lines…)
__int32 EBSDSaveToFile(unsigned __int32 CID, char* FileName, bool WithEdx, bool WithPatterns)
{
	if (pEBSDSaveToFile)
		return pEBSDSaveToFile(CID, FileName, WithEdx, WithPatterns);
	else return -1;
}

// BaseFileName	: Base file name for the result files to export (map images…)
// ExportOptions: Integer representation of export options (Phase=2,IPFX=3,IPFY=4,IPFZ=5,Euler=6)
__int32 EBSDExportData(unsigned __int32 CID, char* BaseFileName, __int32 ExportOptions)
{
	if (pEBSDExportData)
		return pEBSDExportData(CID, BaseFileName, ExportOptions);
	else return -1;
}

// Buffer:Pointer
// BufferSize:integer
// ExportOptions: longint representation of export options (Phase=2,IPFX=3,IPFY=4,IPFZ=5,Euler=6)
__int32 EBSDExportDataBuffer(unsigned __int32 CID, void* Buffer, int& BufferSize, int ExportOptions)
{
	if (pEBSDExportDataBuffer)
		return pEBSDExportDataBuffer(CID, Buffer, BufferSize, ExportOptions);
	else return -1;
}

// BaseFileName	: Base file name for the result list (ctf-file) to export
__int32 EBSDExportResults(unsigned __int32 CID, char* BaseFileName)
{
	if (pEBSDExportResults)
		return pEBSDExportResults(CID, BaseFileName);
	else return -1;
}

// Retrieve EBSD detector position
// Position		: Detector position in mm
__int32 EBSDGetDetectorPosition(unsigned __int32 CID, double& Position)
{
	if (pEBSDGetDetectorPosition)
		return pEBSDGetDetectorPosition(CID, Position);
	else return -1;
}

// Move EBSD detector to specified position
// Position		: Detector position in mm
// Speed		: Detector speed in mm/s:
__int32 EBSDSetDetectorPosition(unsigned __int32 CID, double Position, double Speed)
{
	if (pEBSDSetDetectorPosition)
		return pEBSDSetDetectorPosition(CID, Position, Speed);
	else return -1;
}

__int32 EBSDImageAcquireEx(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY)
{
	if (pEBSDImageAcquireEx)
		return pEBSDImageAcquireEx(CID, Buffer, BufSize, PosX, PosY);
	else return -1;
}

__int32 EBSDImageAcquireWithPC(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY, int NFrameAvg, double& PCX, double& PCY, double& PCL)
{
	if (pEBSDImageAcquireWithPC)
		return pEBSDImageAcquireWithPC(CID, Buffer, BufSize, PosX, PosY, NFrameAvg, PCX, PCY, PCL);
	else return -1;
}

// Acquire pattern images, Buffer returns raw data
__int32 EBSDImageAcquireRawDataFromPosition(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY, int& Width, int& Height, int& PixelBytes)
{
	if (pEBSDImageAcquireRawDataFromPosition)
		return pEBSDImageAcquireRawDataFromPosition(CID, Buffer, BufSize, PosX, PosY, Width, Height, PixelBytes);
	else return -1;
}

__int32 EBSDImageAcquireRawDataFromPositionWithPC(unsigned __int32 CID, void* Buffer, int& BufSize, int PosX, int PosY, int NFrameAvg, double& PCX, double& PCY, double& PCL, int& Width, int& Height, int& PixelBytes)
{
	if (pEBSDImageAcquireRawDataFromPositionWithPC)
		return pEBSDImageAcquireRawDataFromPositionWithPC(CID, Buffer, BufSize, PosX, PosY, NFrameAvg, PCX, PCY, PCL, Width, Height, PixelBytes);
	else return -1;
}

__int32 EBSDPointListImageAcquireWithPC(unsigned __int32 CID, void* Buffer, int& BufSize, unsigned __int32 PointCount, PMultiPointList Points, int NFrameAvg, double& PCX, double& PCY, double& PCL, int& Width, int& Height, int& PixelBytes)
{
	if (pEBSDPointListImageAcquireWithPC)
		return pEBSDPointListImageAcquireWithPC(CID, Buffer, BufSize, PointCount, Points, NFrameAvg, PCX, PCY, PCL, Width, Height, PixelBytes);
	else return -1;
}

__int32 EBSDPointListImageAcquireRawDataWithPC(unsigned __int32 CID, void* Buffer, int& BufSize, unsigned __int32 PointCount, PMultiPointList Points, int NFrameAvg, double& PCX, double& PCY, double& PCL, int& Width, int& Height, int& PixelBytes)
{
	if (pEBSDPointListImageAcquireRawDataWithPC)
		return pEBSDPointListImageAcquireRawDataWithPC(CID, Buffer, BufSize, PointCount, Points, NFrameAvg, PCX, PCY, PCL, Width, Height, PixelBytes);
	else return -1;
}


// Settings include:
// TiltAngle of the Detector
// TiltAzimuthAngle of the Detector;
// ScanRotation
// WD
// DetectorAxis
// DetectorTilt
// PhosphorSize
__int32 EBSDStartCalibration(unsigned __int32 CID, PRTEBSDCalibSettings Settings)
{
	if (pEBSDStartCalibration)
		return pEBSDStartCalibration(CID, Settings);
	else return -1;
}

// Stop EBSD Calibration
__int32  EBSDStopCalibration(unsigned __int32 CID)
{
	if (pEBSDStopCalibration)
		return pEBSDStopCalibration(CID);
	else return -1;
}

// CurrentLine	: not yet in use
// PercentReady	: Calibration state in %
// Running		: Running state of calibration
__int32 EBSDGetCalibrationState(unsigned __int32 CID, __int32& CurrentLine, __int32& PercentReady, bool& Running)
{
	if (pEBSDGetCalibrationState)
		return pEBSDGetCalibrationState(CID, CurrentLine, PercentReady, Running);
	else return -1;
}

__int32 EBSDSaveEBSPImageFromPosition(unsigned __int32 CID, char* aBaseFilename, __int32 X, __int32 Y)
{
	if (pEBSDSaveEBSPImageFromPosition)
		return pEBSDSaveEBSPImageFromPosition(CID, aBaseFilename, X, Y);
	else return -1;
}


__int32 EBSDSetExposureTime(unsigned __int32 CID, __int32 ExposureTime)
{
	if (pEBSDSetExposureTime)
		return pEBSDSetExposureTime(CID, ExposureTime);
	else return -1;
}

__int32 EBSDGetExposureTime(unsigned __int32 CID, __int32& ExposureTime)
{
	if (pEBSDGetExposureTime)
		return pEBSDGetExposureTime(CID, ExposureTime);
	else return -1;
}

// Width:  Current camera width
// Height: Current camera height 
__int32 EBSDGetImageConfiguration(unsigned __int32 CID, __int32& Width, __int32& Height)
{
	if (pEBSDGetImageConfiguration)
		return pEBSDGetImageConfiguration(CID, Width, Height);
	else return -1;
}

__int32 EBSDSetGain(unsigned __int32 CID, __int32 Value)
{
	if (pEBSDSetGain)
		return pEBSDSetGain(CID, Value);
	else return -1;
}

__int32 EBSDGetGain(unsigned __int32 CID, __int32& Value)
{
	if (pEBSDGetGain)
		return pEBSDGetGain(CID, Value);
	else return -1;
}

__int32 EBSDGetTilt(unsigned __int32 CID, double& Value)
{
	if (pEBSDGetTilt)
		return pEBSDGetTilt(CID, Value);
	else return -1;
}

//Count : returns the amount of image format (binning)
__int32 EBSDGetAvailablePatternFormatCount(unsigned __int32 CID, __int32& Count)
{
	if (pEBSDGetAvailablePatternFormatCount)
		return pEBSDGetAvailablePatternFormatCount(CID, Count);
	else return -1;
}

//FormatIndex: Seletion index of image format
//Width:  Camera Width
//Height: Camera Height
__int32 EBSDGetAvailablePatternFormat(unsigned __int32 CID, const __int32 FormatIndex, __int32& Width, __int32& Height)
{
	if (pEBSDGetAvailablePatternFormat)
		return pEBSDGetAvailablePatternFormat(CID, FormatIndex, Width, Height);
	else return -1;
}

//FormatIndex: The choosen Index for Camera Format 
__int32 EBSDSetPatternFormat(unsigned __int32 CID, const __int32 FormatIndex)
{
	if (pEBSDSetPatternFormat)
		return pEBSDSetPatternFormat(CID, FormatIndex);
	else return -1;
}

//Value: true (16bit Mode), false (8 bit Mode)
__int32 EBSDSetPattern16bitMode(unsigned __int32 CID, const bool Value)
{
	if (pEBSDSetPattern16bitMode)
		return pEBSDSetPattern16bitMode(CID, Value);
	else return -1;
}

__int32 EBSDGetEstimatedMappingTime(unsigned __int32 CID, __int32& Time)
{
	if (pEBSDGetEstimatedMappingTime)
		return pEBSDGetEstimatedMappingTime(CID, Time);
	else return -1;
}

__int32 EBSDStartAcquisitionFromPointList(unsigned __int32 CID, PPointArray PointList, __int32 pointcount)
{
	if(pEBSDStartAcquisitionFromPointList)
		return pEBSDStartAcquisitionFromPointList(CID, PointList, pointcount);
	else 
		return -1;
}

__int32 EBSDGetPointResults(unsigned __int32 CID, PEBSDIndexingResultArray PointResults, __int32 & pointcount)
{
	if(pEBSDGetPointResults)
		return pEBSDGetPointResults(CID, PointResults, pointcount);
	else
		return -1;
}
