// swift-tools-version: 5.9
import PackageDescription
import AppleProductTypes
let package = Package(
 name:"My Life on Earth",platforms:[.iOS("18.0")],
 products:[.iOSApplication(name:"My Life on Earth",targets:["Earth"],bundleIdentifier:"local.earth.yearbook",teamIdentifier:"",displayVersion:"1.0",bundleVersion:"1",appIcon:.placeholder(icon:.globe),accentColor:.presetColor(.blue),supportedDeviceFamilies:[.phone,.pad],supportedInterfaceOrientations:[.portrait,.landscapeLeft,.landscapeRight,.portraitUpsideDown(.when(deviceFamilies:[.pad]))],capabilities:[.photoLibrary(purposeString:"Create a private yearbook from your photos and their locations. 在设备上读取照片和地点，生成年回放。")])],
 targets:[.executableTarget(name:"Earth",path:".",resources:[.process("Assets")])])
