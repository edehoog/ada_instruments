/*
Bruker.API.M4.cpp
Implementation for Bruker Esprit-Interface

Microsoft Visual Studio 2015
*/

#include "stdafx.h"
#include <windows.h>
#include <stdio.h>
#include "Bruker.API.M4.h"

// type definitions for callback functions
typedef __int32 (WINAPI *PWaitForStage)(unsigned __int32 CID);
typedef __int32 (WINAPI *PMoveStageToXY)(unsigned __int32 CID, double X, double Y, double Speed, double Acc, bool Wait);
typedef __int32 (WINAPI *PMoveStageToZ)(unsigned __int32 CID, double Z, double Speed, double Acc, bool Wait);
typedef __int32 (WINAPI *PMoveStage)(unsigned __int32 CID, double XSpeed, double YSpeed, double ZSpeed, double XYAcc, double ZAcc);
typedef __int32 (WINAPI *PGetStagePositionAndState)(unsigned __int32 CID, double& X, double& Y, double& Z, bool& Moving, int& State);
typedef __int32 (WINAPI *PStopStage)(unsigned __int32 CID);
typedef __int32 (WINAPI *PDisableImageAcquisition)(unsigned __int32 CID);
typedef __int32 (WINAPI *PEnableImageAcquisition)(unsigned __int32 CID);
typedef __int32 (WINAPI *PGetCameraCount)(unsigned __int32 CID, __int32& CameraCount);
typedef __int32 (WINAPI *PGetCameraImage)(unsigned __int32 CID, __int32 ImgWidth, bool HighQuality, __int32 CameraIndex, void* ImageBuffer, __int32& BufferSize);
typedef __int32 (WINAPI *PGetCameraConfiguration)(unsigned __int32 CID, __int32 CameraIndex, double& ExposureTime, double& Gamma, double& Gain);
typedef __int32 (WINAPI *PSetCameraConfiguration)(unsigned __int32 CID, __int32 CameraIndex, double ExposureTime, double Gamma, double Gain);
typedef __int32 (WINAPI *PGetCameraProps)(unsigned __int32 CID, __int32 CameraIndex, __int32& aWidth, __int32& aHeight, __int32& aPixelFormat);
typedef __int32 (WINAPI *PAutofocus)(unsigned __int32 CID);
typedef __int32 (WINAPI *PHyMapStart)(unsigned __int32 CID, __int32 SPU, double Left, double Top, double Right, double Bottom, unsigned __int32 PointCountX, double PointTime);
typedef __int32 (WINAPI *PHyMapStartwMeander)(unsigned __int32 CID, __int32 SPU, double Left, double Top, double Right, double Bottom, unsigned __int32 PointCountX, double PointTime,bool Meander);

// DLL Handle
HMODULE hM4DllBaseAddress;

// global callback function pointers
PWaitForStage pWaitForStage = NULL;
PMoveStageToXY pMoveStageToXY = NULL;
PMoveStageToZ pMoveStageToZ = NULL; 
PMoveStage pMoveStage = NULL; 
PGetStagePositionAndState pGetStagePositionAndState = NULL;
PStopStage pStopStage = NULL;
PDisableImageAcquisition pDisableImageAcquisition = NULL;
PEnableImageAcquisition pEnableImageAcquisition = NULL;
PGetCameraCount pGetCameraCount = NULL;
PGetCameraImage pGetCameraImage = NULL;
PGetCameraConfiguration pGetCameraConfiguration = NULL;
PSetCameraConfiguration pSetCameraConfiguration = NULL;
PGetCameraProps pGetCameraProps = NULL;
PAutofocus pAutofocus = NULL;
PHyMapStart pHyMapStart = NULL; 
pHyMapStartwMeander pHyMapStartwMeander = NULL;

bool LoadM4API()
{
	LoadCommonFunctions(csApiM4LibFile);
	hM4DllBaseAddress = LoadLibrary(csApiM4LibFile);

	if (!hM4DllBaseAddress)
	{
		TCHAR buf[100];
		_stprintf_s(buf, _T("Failed to load DLL %s \n"), csApiM4LibFile);
		OutputDebugString(buf);
		return false;
	}
	pWaitForStage = (PWaitForStage)GetProcAddress(hM4DllBaseAddress, "WaitForStage");
	if (!pWaitForStage) OutputDebugString(_T("Failed to Load DLL function WaitForStage\n"));

	pMoveStageToXY = (PMoveStageToXY)GetProcAddress(hM4DllBaseAddress, "MoveStageToXY");
	if (!pMoveStageToXY) OutputDebugString(_T("Failed to Load DLL function MoveStageToXY\n"));
	
	pMoveStageToZ = (PMoveStageToZ)GetProcAddress(hM4DllBaseAddress, "MoveStageToZ");
	if (!pMoveStageToZ) OutputDebugString(_T("Failed to Load DLL function MoveStageToZ\n"));

	pMoveStage = (PMoveStage)GetProcAddress(hM4DllBaseAddress, "MoveStage");
	if (!pMoveStage) OutputDebugString(_T("Failed to Load DLL function MoveStage\n"));

	pGetStagePositionAndState = (PGetStagePositionAndState)GetProcAddress(hM4DllBaseAddress, "GetStagePositionAndState");
	if (!pGetStagePositionAndState) OutputDebugString(_T("Failed to Load DLL function GetStagePositionAndState\n"));
	
	pStopStage = (PStopStage)GetProcAddress(hM4DllBaseAddress, "StopStage");
	if (!pStopStage) OutputDebugString(_T("Failed to Load DLL function StopStage\n"));

	pDisableImageAcquisition = (PDisableImageAcquisition)GetProcAddress(hM4DllBaseAddress, "DisableImageAcquisition");
	if (!pDisableImageAcquisition) OutputDebugString(_T("Failed to Load DLL function DisableImageAcquisition\n"));

	pEnableImageAcquisition = (PEnableImageAcquisition)GetProcAddress(hM4DllBaseAddress, "EnableImageAcquisition");
	if (!pEnableImageAcquisition) OutputDebugString(_T("Failed to Load DLL function EnableImageAcquisition\n"));

	pGetCameraCount = (PGetCameraCount)GetProcAddress(hM4DllBaseAddress, "GetCameraCount");
	if (!pGetCameraCount) OutputDebugString(_T("Failed to Load DLL function GetCameraCount\n"));

	pGetCameraImage = (PGetCameraImage)GetProcAddress(hM4DllBaseAddress, "GetCameraImage");
	if (!pGetCameraImage) OutputDebugString(_T("Failed to Load DLL function GetCameraImage\n"));

	pGetCameraConfiguration = (PGetCameraConfiguration)GetProcAddress(hM4DllBaseAddress, "GetCameraConfiguration");
	if (!pGetCameraConfiguration) OutputDebugString(_T("Failed to Load DLL function GetCameraConfiguration\n"));

	pSetCameraConfiguration = (PSetCameraConfiguration)GetProcAddress(hM4DllBaseAddress, "SetCameraConfiguration");
	if (!SetCameraConfiguration) OutputDebugString(_T("Failed to Load DLL function SetCameraConfiguration\n"));

	pGetCameraProps = (PGetCameraProps)GetProcAddress(hM4DllBaseAddress, "GetCameraProps");
	if (!pGetCameraProps) OutputDebugString(_T("Failed to Load DLL function GetCameraProps\n"));
	pAutofocus = (PAutofocus)GetProcAddress(hM4DllBaseAddress, "Autofocus");
	if (!pAutofocus) OutputDebugString(_T("Failed to Load DLL function Autofocus\n"));
	pHyMapStart = (PHyMapStart)GetProcAddress(hM4DllBaseAddress, "HyMapStart");
	if (!pHyMapStart) OutputDebugString(_T("Failed to Load DLL function HyMapStart\n"));
	
	pHyMapStartwMeander = (pHyMapStartwMeander)GetProcAddress(hM4DllBaseAddress, "HyMapStartwMeander");
	if (!pHyMapStartwMeander) OutputDebugString(_T("Failed to Load DLL function HyMapStartwMeander\n"));


	return true;
}

__int32 WaitForStage(unsigned __int32 CID)
{
	if (pWaitForStage)
		return pWaitForStage(CID);
	else return -1;
}

// move stage in x-y plane to a given position
// X,Y      : position values
// Speed    : speed to be used for movement
// Acc      : acceleration to be used for movement
// Wait     : wait until motor stops
__int32 MoveStageToXY(unsigned __int32 CID, double X, double Y, double Speed, double Acc, bool Wait)
{
	if (pMoveStageToXY)
		return pMoveStageToXY(CID, X, Y, Speed, Acc, Wait);
	else return -1;
}

// move stage in z direction to a given position
// Z        : position value
// Speed    : speed to be used for movement
// Acc      : acceleration to be used for movement
// Wait     : wait until motor stops
__int32 MoveStageToZ(unsigned __int32 CID, double Z, double Speed, double Acc, bool Wait)
{
	if (pMoveStageToZ)
		return pMoveStageToZ(CID, Z, Speed, Acc, Wait);
	else return -1;
}

// move stage in x-y-z, position and stop has to be controlled by caller
// XSpeed   : speed to be used for movement in X direction
// YSpeed   : speed to be used for movement in Y direction
// ZSpeed   : speed to be used for movement in Z direction
// XYAcc    : acceleration to be used for movement in x-y plane
// ZAcc     : acceleration to be used for movement in z direction
__int32 MoveStage(unsigned __int32 CID, double XSpeed, double YSpeed, double ZSpeed, double XYAcc, double ZAcc)
{
	if (pMoveStage)
		return pMoveStage(CID, XSpeed, YSpeed, ZSpeed, XYAcc, ZAcc);
	else return -1;
}

// check current stage position an stage state
// X,Y,Z    : position values
// Moving   : stage is moving or not
// State    : error flag, normally = 0, otherwise error
__int32 GetStagePositionAndState(unsigned __int32 CID, double& X, double& Y, double& Z, bool& Moving, int& State)
{
	if (pGetStagePositionAndState)
		return pGetStagePositionAndState(CID, X, Y, Z, Moving, State);
	else return -1;
}
// stop stage immedialtely
__int32 StopStage(unsigned __int32 CID)
{
	if (pStopStage)
		return pStopStage(CID);
	else return -1;
}
//--------------------------------------------------------------------------------------
// Camera functions
//--------------------------------------------------------------------------------------

// disable image acquisition from camera
__int32 DisableImageAcquisition(unsigned __int32 CID)
{
	if (pDisableImageAcquisition)
		return pDisableImageAcquisition(CID);
	else return -1;
}
// enable image acquisition from camera
__int32 EnableImageAcquisition(unsigned __int32 CID)
{
	if (pEnableImageAcquisition)
		return pEnableImageAcquisition(CID);
	else return -1;
}
// get camera count
__int32 GetCameraCount(unsigned __int32 CID, __int32& CameraCount)
{
	if (pGetCameraCount)
		return pGetCameraCount(CID, CameraCount);
	else return -1;
}
// get camera image
__int32 GetCameraImage(unsigned __int32 CID, __int32 ImgWidth, bool HighQuality, __int32 CameraIndex, void* ImageBuffer, __int32& BufferSize)
{
	if (pGetCameraImage)
		return pGetCameraImage(CID, ImgWidth, HighQuality, CameraIndex, ImageBuffer, BufferSize);
	else return -1;
}
// get camera configuration
__int32 GetCameraConfiguration(unsigned __int32 CID, __int32 CameraIndex, double& ExposureTime, double& Gamma, double& Gain)
{
	if (pGetCameraConfiguration)
		return pGetCameraConfiguration(CID, CameraIndex, ExposureTime, Gamma, Gain);
	else return -1;
}
// set camera configuration
__int32 SetCameraConfiguration(unsigned __int32 CID, __int32 CameraIndex, double ExposureTime, double Gamma, double Gain)
{
	if (pSetCameraConfiguration)
		return pSetCameraConfiguration(CID, CameraIndex, ExposureTime, Gamma, Gain);
	else return -1;
}
//get camera props
__int32 GetCameraProps(unsigned __int32 CID, __int32 CameraIndex, __int32& aWidth, __int32& aHeight, __int32& aPixelFormat)
{
	if (pGetCameraProps)
		return pGetCameraProps(CID, CameraIndex, aWidth, aHeight, aPixelFormat);
	else return -1;
}
//Autofocus
__int32 Autofocus(unsigned __int32 CID)
{
	if (pAutofocus)
		return pAutofocus(CID);
	else return -1;
}
//--------------------------------------------------------------------------------------
// HyperMap start function (specific for M4/M6)
//--------------------------------------------------------------------------------------
// SPU            : Spectrometer to be used for mapping, normally '1'
// Left,Top,
// Right,Bottom   : Positions of map rectangle corners in mm
// PointCountX    : number of acquisition points horizontally, number of points vertically is calculated from that number and the map rectangle
// PointTime      : acquisition time per point in ms 
__int32 HyMapStart(unsigned __int32 CID, __int32 SPU, double Left, double Top, double Right, double Bottom, unsigned __int32 PointCountX, double PointTime)
{
	if (pHyMapStart)
		return pHyMapStart(CID, SPU, Left, Top, Right, Bottom, PointCountX, PointTime);
	else return -1;
}

// HyperMap start function with Meander (specific for M4/M6)
// SPU            : Spectrometer to be used for mapping, normally '1'
// Left,Top,
// Right,Bottom   : Positions of map rectangle corners in mm
// PointCountX    : number of acquisition points horizontally, number of points vertically is calculated from that number and the map rectangle
// PointTime      : acquisition time per point in ms 
// Meander		  : Meander 	
__int32 HyMapStartwMeander(unsigned __int32 CID, __int32 SPU, double Left, double Top, double Right, double Bottom, unsigned __int32 PointCountX, double PointTime, bool Meander)
{
	if (pHyMapStart)
		return pHyMapStart(CID, SPU, Left, Top, Right, Bottom, PointCountX, PointTime,Meander);
	else return -1;
}