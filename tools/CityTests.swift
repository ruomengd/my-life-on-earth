import Foundation
// Compile to work/city-tests so Bundle.main sees the offline index next to it.
@main struct CityTests {
 static func main() {
 let samples:[(Double,Double,String)]=[
 (25.796,-80.29,"Miami"),(41.026,28.975,"Istanbul"),
 (40.678,-73.983,"New York City"),(51.507,-0.12,"London"),
 (48.86,2.34,"Paris"),(35.66,139.7,"Tokyo"),(31.14,121.66,"Shanghai"),
 (37.44,-122.16,"Palo Alto"),(35.91,-79.03,"Chapel Hill")]
 for (lat,lon,name) in samples {
 let p=nearest(lat,lon)
 precondition(p.name==name && !p.district,"Expected \(name), got \(p.name)")
 }
 let mixed=[[0.0,37.44,-122.16],[1.0,37.78,-122.42],[2.0,37.77,-122.41]]
 precondition(stopCity(mixed).name=="San Francisco")
 let city=nearest(41.026,28.975)
 precondition(areaLabel([[0,41.026,28.975]],city:city)==["Eminönü","埃米诺努"])
 precondition(areaLabel([[0,25.796,-80.290]],city:nearest(25.796,-80.290))==["Airport","机场"])
 precondition(areaLabel([[0,41.026,28.975],[0,0,0]],city:city)==["",""])
 print("City and neighborhood checks passed")
 }
}
