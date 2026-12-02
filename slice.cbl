       IDENTIFICATION DIVISION.
       PROGRAM-ID. SLICE.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-OUT   PIC X(3).
       01 WS-NUM   PIC 9(6).
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 'ABCDEFGH' TO STUB-FLD.
           MOVE STUB-FLD(3:2) TO WS-OUT.
           DISPLAY "A=[" WS-OUT "]".
           MOVE STUB-FLD(7:) TO WS-OUT.
           DISPLAY "B=[" WS-OUT "]".
           MOVE STUB-FLD(7:4) TO WS-OUT.
           DISPLAY "C=[" WS-OUT "]".
           MOVE 123456 TO WS-NUM.
           MOVE WS-NUM(2:3) TO WS-OUT.
           DISPLAY "D=[" WS-OUT "]".
           IF STUB-FLD(1:2) = 'AB'
               DISPLAY "E EQUAL"
           END-IF.
           DISPLAY "F=[" STUB-FLD(5:2) "]".
           STOP RUN.