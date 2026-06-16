@Entry
@Component
struct Index {
  @State message: string = 'CSDI_HW ohosTest running';

  build() {
    Row() {
      Column() {
        Text(this.message)
          .fontSize(36)
          .fontWeight(FontWeight.Bold)
      }
      .width('100%')
    }
    .height('100%')
  }
}
