/* Exercise existing actual firmware debounce policy, not schematic analog/boot ROM. */
#include "policy.h"
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
static void test_exhaustive(void) {
 for(unsigned m=0;m<(1u<<16);m++) {
  debounce_t d={.stable=1};unsigned presses=0,releases=0;
  int stable=1,count=0;unsigned expected_press=0,expected_release=0;
  for(int i=0;i<16;i++) {
   int b=(m>>i)&1u;
   int changed=debounce_update(&d,b,4);
   if(changed){if(b)releases++;else presses++;}
   if(b==stable)count=0;else if(++count==4){stable=b;count=0;if(b)expected_release++;else expected_press++;}
   assert(d.stable==stable);
  }
  assert(presses==expected_press&&releases==expected_release);
 }
}
int main(void){
 test_exhaustive();printf("PASS 65536 16-sample bounce sequences vs four-sample reference\n");
 debounce_t d[3]={{.stable=1},{.stable=1},{.stable=1}};unsigned count[3]={0};
 for(int t=0;t<3000;t++) {
  int v[3]={!(t>=10&&t<12)&&!(t>=30&&t<50)&&!(t>=70&&t<170),!(t>=300&&t<600),!(t>=900&&t<920)};
  for(int j=0;j<3;j++) if(debounce_update(&d[j],v[j],4)&&!v[j])count[j]++;
 }
 assert(count[0]==2&&count[1]==1&&count[2]==1);
 printf("PASS short pulse rejected; action 2, power sense 1, BOOT read 1, long hold no repeat\n");
 printf("MARGIN independent QON cold wake, CHIP_EN reset and boot strap voltage/ROM need physical test\n");
}
