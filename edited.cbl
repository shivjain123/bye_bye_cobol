       IDENTIFICATION DIVISION.
       PROGRAM-ID. EDITED.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-AMT     PIC S9(7)V99.
       01 WS-PACKED  PIC S9(5)V99 COMP-3.
       01 ED-REC.
          05 ED-A    PIC $$,$$9.99.
          05 ED-B    PIC ZZ,ZZ9.99.
          05 ED-C    PIC +99999999.99.
          05 ED-D    PIC -ZZ9.99.
          05 ED-E    PIC ZZ9.99CR.
          05 ED-F    PIC **,**9.99.
          05 ED-G    PIC 99/99/99.
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 1234.5 TO WS-AMT.
           MOVE WS-AMT TO ED-A.
           DISPLAY "A1=[" ED-A "]".
           MOVE 5 TO ED-A.
           DISPLAY "A2=[" ED-A "]".
           MOVE 123.45 TO WS-PACKED.
           MOVE WS-PACKED TO ED-A.
           DISPLAY "A3=[" ED-A "]".
           MOVE ZERO TO ED-A.
           DISPLAY "A4=[" ED-A "]".
           MOVE WS-AMT TO ED-B.
           DISPLAY "B1=[" ED-B "]".
           MOVE 5 TO ED-B.
           DISPLAY "B2=[" ED-B "]".
           MOVE 1234.5 TO ED-C.
           DISPLAY "C1=[" ED-C "]".
           MOVE -5 TO ED-C.
           DISPLAY "C2=[" ED-C "]".
           MOVE 5 TO ED-D.
           DISPLAY "D1=[" ED-D "]".
           MOVE -5 TO ED-D.
           DISPLAY "D2=[" ED-D "]".
           MOVE 12.5 TO ED-E.
           DISPLAY "E1=[" ED-E "]".
           MOVE -12.5 TO ED-E.
           DISPLAY "E2=[" ED-E "]".
           MOVE 5 TO ED-F.
           DISPLAY "F1=[" ED-F "]".
           MOVE 1234.5 TO ED-F.
           DISPLAY "F2=[" ED-F "]".
           MOVE 311224 TO ED-G.
           DISPLAY "G1=[" ED-G "]".
           MOVE 10125 TO ED-G.
           DISPLAY "G2=[" ED-G "]".
           DISPLAY "REC=[" ED-REC "]".
           INITIALIZE ED-REC.
           DISPLAY "I1=[" ED-A "]".
           DISPLAY "I2=[" ED-G "]".
           STOP RUN.