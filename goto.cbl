       IDENTIFICATION DIVISION.
       PROGRAM-ID. GOTOTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-N        PIC 9(02).
       PROCEDURE DIVISION.
       MAIN-PARA.
           DISPLAY 'START'.
           MOVE 0 TO WS-N.
           PERFORM CHECK-IT THRU CHECK-EXIT.
           DISPLAY 'AFTER PERFORM'.
           GO TO LOOP-PARA.
       SKIPPED.
           DISPLAY 'SHOULD NOT PRINT'.
       LOOP-PARA.
           ADD 1 TO WS-N.
           DISPLAY 'N IS ' WS-N.
           IF WS-N < 3
               GO TO LOOP-PARA
           END-IF.
           DISPLAY 'DONE'.
           STOP RUN.
       CHECK-IT.
           IF WS-N = 0
               GO TO CHECK-EXIT
           END-IF.
           DISPLAY 'NOT REACHED'.
       CHECK-EXIT.
           EXIT.