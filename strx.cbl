       IDENTIFICATION DIVISION.
       PROGRAM-ID. STRX.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-OUT PIC X(10).
       01 WS-PTR PIC 99 VALUE 1.
       01 WS-A PIC X(3) VALUE 'ABC'.
       01 WS-B PIC X(5) VALUE 'DEFGH'.
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE '..........' TO WS-OUT
           MOVE 1 TO WS-PTR
           STRING 'AB' DELIMITED BY SIZE INTO WS-OUT WITH POINTER WS-PTR
           DISPLAY 'P1 [' WS-OUT '] ' WS-PTR
           STRING WS-A DELIMITED BY SIZE
                  '-' DELIMITED BY SIZE
               INTO WS-OUT WITH POINTER WS-PTR
           DISPLAY 'P2 [' WS-OUT '] ' WS-PTR
           MOVE '..........' TO WS-OUT
           MOVE 8 TO WS-PTR
           STRING WS-B DELIMITED BY SIZE
               INTO WS-OUT WITH POINTER WS-PTR
               ON OVERFLOW
                   DISPLAY 'P3 OVERFLOW'
               NOT ON OVERFLOW
                   DISPLAY 'P3 OK'
           END-STRING
           DISPLAY 'P3 [' WS-OUT '] ' WS-PTR
           MOVE '..........' TO WS-OUT
           MOVE 1 TO WS-PTR
           STRING 'XY' DELIMITED BY SIZE
               INTO WS-OUT WITH POINTER WS-PTR
               ON OVERFLOW
                   DISPLAY 'P4 OVERFLOW'
               NOT ON OVERFLOW
                   DISPLAY 'P4 OK'
           END-STRING
           DISPLAY 'P4 [' WS-OUT '] ' WS-PTR
           MOVE 0 TO WS-PTR
           STRING 'Q' DELIMITED BY SIZE INTO WS-OUT WITH POINTER WS-PTR
               ON OVERFLOW DISPLAY 'P5 BAD POINTER'
           END-STRING
           DISPLAY 'P5 [' WS-OUT '] ' WS-PTR
           STRING WS-B DELIMITED BY SIZE
                  WS-B DELIMITED BY SIZE
                  WS-B DELIMITED BY SIZE
               INTO WS-OUT
               ON OVERFLOW
                   DISPLAY 'P6 OVERFLOW'
           END-STRING
           DISPLAY 'P6 [' WS-OUT ']'
           STRING 'ZZ' DELIMITED BY SIZE INTO WS-OUT
               ON OVERFLOW DISPLAY 'P7 OVERFLOW'.
           DISPLAY 'P7 [' WS-OUT ']'
           STOP RUN.
