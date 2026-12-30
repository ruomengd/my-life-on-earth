import Foundation
import ImageIO
import CoreGraphics
import UniformTypeIdentifiers
// Apply EXIF exactly once, including the mirrored variants. Discard metadata.
func upright(_ data:Data,limit:Int=960)->CGImage?{
 guard let src=CGImageSourceCreateWithData(data as CFData,nil) else{return nil}
 let options:[CFString:Any]=[kCGImageSourceCreateThumbnailFromImageAlways:true,kCGImageSourceCreateThumbnailWithTransform:true,kCGImageSourceThumbnailMaxPixelSize:limit]
 return CGImageSourceCreateThumbnailAtIndex(src,0,options as CFDictionary)
}
func strippedJPEG(_ image:CGImage)->Data?{
 let out=NSMutableData()
 guard let dst=CGImageDestinationCreateWithData(out,UTType.jpeg.identifier as CFString,1,nil) else{return nil}
 CGImageDestinationAddImage(dst,image,[kCGImageDestinationLossyCompressionQuality:0.85,kCGImagePropertyOrientation:1] as CFDictionary)
 return CGImageDestinationFinalize(dst) ? out as Data:nil
}
