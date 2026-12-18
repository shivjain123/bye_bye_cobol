       IDENTIFICATION DIVISION.
       PROGRAM-ID. RND.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-A     PIC 9(3)V99 VALUE 2.25.
       01 WS-I     PIC 9(3).
       01 WS-D     PIC 9V9.
       01 WS-N     PIC S9(3)V9.
       01 WS-BIG   PIC 999 VALUE 999.
       01 WS-SMALL PIC 99 VALUE 7.
       01 WS-ZERO  PIC 9 VALUE 0.
       01 WS-R     PIC 99 VALUE 55.
       01 WS-T     PIC 999 VALUE 5.
       PROCEDURE DIVISION.
       MAIN-PARA.
           COMPUTE WS-I = 2.5
           DISPLAY 'TRUNC ' WS-I
           COMPUTE WS-I ROUNDED = 2.5
           DISPLAY 'ROUND ' WS-I
           COMPUTE WS-D = WS-A
           DISPLAY 'D1 ' WS-D
           COMPUTE WS-D ROUNDED = WS-A
           DISPLAY 'D2 ' WS-D
           ADD 0.05 TO WS-D ROUNDED
           DISPLAY 'D3 ' WS-D
           COMPUTE WS-N ROUNDED = 0 - WS-A
           DISPLAY 'N ' WS-N
           ADD 1 TO WS-BIG
               ON SIZE ERROR
                   DISPLAY 'ERR1 ' WS-BIG
               NOT ON SIZE ERROR
                   DISPLAY 'OK1'
           END-ADD
           ADD 1 TO WS-SMALL ON SIZE ERROR DISPLAY 'ERR2' NOT ON SIZE ERROR DISPLAY 'OK2 ' WS-SMALL END-ADD
           DIVIDE WS-R BY WS-ZERO GIVING WS-T
               ON SIZE ERROR DISPLAY 'DIV0 ' WS-T
           END-DIVIDE
           DIVIDE WS-R BY 4 GIVING WS-T ROUNDED
               ON SIZE ERROR DISPLAY 'ERR3'
               NOT ON SIZE ERROR DISPLAY 'DIV ' WS-T
           END-DIVIDE
           COMPUTE WS-SMALL ROUNDED = 99.5
               ON SIZE ERROR DISPLAY 'ERR4 ' WS-SMALL
           END-COMPUTE
           MULTIPLY WS-BIG BY 2 GIVING WS-T
               ON SIZE ERROR DISPLAY 'ERR5'.
           DISPLAY 'END'
           STOP RUN.
